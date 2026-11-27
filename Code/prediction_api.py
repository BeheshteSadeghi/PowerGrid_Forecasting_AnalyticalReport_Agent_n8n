import base64
import binascii

import numpy as np
import pandas as pd
from flask import Flask, jsonify, request
from xgboost import XGBRegressor
from xgboost.core import XGBoostError

from features import FEATURES, load_history, time_features


app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 4 * 1024 * 1024


def apply_model_and_predict(records, model_base64):
    history = load_history(records)
    past_index = pd.date_range(end=history.index[-1], periods=24, freq='h')
    past = history.reindex(past_index)
    if past.isna().any():
        raise ValueError('Forecasting needs 24 consecutive hourly readings.')
    future_index = pd.date_range(start=past_index[-1] + pd.Timedelta(hours=1),
                                 periods=24, freq='h')

    model = XGBRegressor(n_jobs=2)
    try:
        model.load_model(bytearray(base64.b64decode(model_base64, validate=True)))
    except (XGBoostError, ValueError, TypeError, binascii.Error) as error:
        raise ValueError('Invalid XGBoost model. Retrain it using the current training API.') from error
    if model.get_booster().feature_names != FEATURES:
        raise ValueError('The supplied model was trained on a different feature schema.')
    future = model.predict(time_features(future_index, past.to_numpy()))

    def rows(index, values, measurement):
        return [
            {'datetime': time.strftime('%Y-%m-%dT%H:%M:%S'), f'{measurement}_load': float(value),
             'type': measurement}
            for time, value in zip(index, values)
        ]

    def stats(values):
        return {'average': float(np.mean(values)), 'max': float(np.max(values)),
                'min': float(np.min(values))}

    return {
        'past_24h_data': rows(past_index, past, 'actual'),
        'future_24h_data': rows(future_index, future, 'predicted'),
        'statistics': {'past_24h': stats(past), 'future_24h': stats(future)},
    }


@app.post('/predict')
def predict_load():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get('model_data'), str):
        return jsonify(error='Provide model_data and new_data.'), 400
    try:
        return jsonify(apply_model_and_predict(data.get('new_data'), data['model_data']))
    except ValueError as error:
        return jsonify(error=str(error)), 400


if __name__ == '__main__':
    app.run(port=5002)
