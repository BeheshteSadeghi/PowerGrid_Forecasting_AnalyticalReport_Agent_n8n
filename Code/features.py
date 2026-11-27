import numpy as np
import pandas as pd


FEATURES = ['hour_of_day', 'day_of_week', 'month', 'lag_24']


def load_history(records):
    if not isinstance(records, list) or not records or not all(isinstance(row, dict) for row in records):
        raise ValueError('Provide a nonempty list of hourly load records.')
    frame = pd.DataFrame.from_records(records)
    if 'datetime' not in frame and 'hour' in frame:
        frame['datetime'] = frame['hour']
    if 'actual_load' not in frame and 'actual_total_load_mw' in frame:
        frame['actual_load'] = frame['actual_total_load_mw']
    if not {'datetime', 'actual_load'} <= set(frame):
        raise ValueError('Each load record needs datetime and actual_load.')
    times = pd.to_datetime(frame['datetime'], format='mixed', errors='coerce', utc=True)
    loads = pd.to_numeric(frame['actual_load'], errors='coerce')
    if times.isna().any() or (times != times.dt.floor('h')).any() or not np.isfinite(loads).all():
        raise ValueError('Load records need hour-aligned timestamps and finite numeric values.')
    if times.duplicated().any():
        raise ValueError('Load records contain duplicate timestamps.')
    return pd.Series(loads.to_numpy(dtype=float), index=pd.DatetimeIndex(times), name='actual_load').sort_index()


def time_features(index, lag):
    return pd.DataFrame({
        'hour_of_day': index.hour,
        'day_of_week': index.dayofweek,
        'month': index.month,
        'lag_24': lag,
    }, index=index)[FEATURES]
