import os
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify


app = Flask(__name__)


def read_records(environment_variable, default_filename):
    path = Path(os.environ.get(environment_variable, default_filename))
    try:
        frame = pd.read_csv(path)
    except FileNotFoundError:
        return jsonify(error=f'Configure {environment_variable} with a local CSV path.'), 404
    except (OSError, pd.errors.ParserError, pd.errors.EmptyDataError):
        app.logger.exception('Unable to read configured data file')
        return jsonify(error='The configured CSV could not be read.'), 500
    return jsonify(frame.astype(object).where(frame.notna(), None).to_dict(orient='records'))


@app.get('/get-generation-data')
def get_generation_data():
    return read_records('GENERATION_DATA_PATH', 'hourly_generation.csv')


@app.get('/get-load-data')
def get_load_data():
    return read_records('LOAD_DATA_PATH', 'hourly_load.csv')


if __name__ == '__main__':
    app.run(port=5001)
