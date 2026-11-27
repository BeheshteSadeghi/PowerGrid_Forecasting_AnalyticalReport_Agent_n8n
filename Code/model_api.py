import base64
from datetime import datetime, timezone

import pandas as pd
from flask import Flask, jsonify, request
from xgboost import XGBRegressor

from features import FEATURES, load_history, time_features


app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 4 * 1024 * 1024


@app.post('/train')
def train_model():
    try:
        load = load_history(request.get_json(silent=True))
        lag = load.shift(freq=pd.Timedelta(hours=24)).reindex(load.index).dropna()
        if len(lag) < 24:
            raise ValueError('Training needs at least 24 observations with a matching previous-day hour.')
    except ValueError as error:
        return jsonify(error=str(error), status='failed'), 400

    model = XGBRegressor(n_estimators=200, max_depth=6, learning_rate=0.05,
                         objective='reg:squarederror', random_state=42, n_jobs=2)
    model.fit(time_features(lag.index, lag), load.loc[lag.index])
    encoded = base64.b64encode(model.get_booster().save_raw(raw_format='ubj')).decode('ascii')
    return jsonify(model=encoded, trained_at=datetime.now(timezone.utc).isoformat(),
                   features=FEATURES, status='success')


if __name__ == '__main__':
    app.run(port=5000)
