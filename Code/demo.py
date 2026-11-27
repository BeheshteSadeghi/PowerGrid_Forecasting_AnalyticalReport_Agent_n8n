from datetime import datetime, timedelta
from math import sin, tau

from model_api import app as training_app
from prediction_api import app as prediction_app


def main():
    start = datetime(2025, 1, 1)
    history = [
        {'datetime': (start + timedelta(hours=hour)).isoformat(),
         'actual_load': 1000 + 120 * sin(tau * (hour % 24) / 24)}
        for hour in range(24 * 7)
    ]
    response = training_app.test_client().post('/train', json=history)
    if response.status_code != 200:
        raise RuntimeError(f'Training failed: {response.get_json()}')
    forecast = prediction_app.test_client().post(
        '/predict', json={'model_data': response.get_json()['model'], 'new_data': history[-24:]}
    )
    forecast_data = forecast.get_json()
    if forecast.status_code != 200 or len(forecast_data.get('future_24h_data', [])) != 24:
        raise RuntimeError(f'Forecast failed: {forecast_data}')
    print('Hour                    Predicted load')
    for row in forecast_data['future_24h_data']:
        print(f"{row['datetime']}     {row['predicted_load']:9.1f} MW")


if __name__ == '__main__':
    main()
