# Power Grid Forecasting & Reports

Forecasts hourly grid load and uses n8n to coordinate ingestion, retraining and report delivery.

[Run the project](#quick-start) · [Verification](#verification) · [Files](#repository-map)

| | |
| --- | --- |
| Stack | XGBoost · Flask · PostgreSQL · n8n |
| Entry point | [`Code/demo.py`](Code/demo.py) |
| Focus | n8n · xgboost · postgresql · load-forecasting · time-series |

## How it works

```mermaid
flowchart LR
    A["Hourly CSV"]
    B["PostgreSQL"]
    C["XGBoost forecast"]
    D["n8n"]
    E["email and Telegram"]
    A --> B --> C --> D --> E
```

[Reference architecture](architecture.png) · [Sample report gallery](Output/)

## Quick start

![Architecture linking the data APIs, n8n, PostgreSQL, and report delivery](architecture.png)

## Run the forecasting demo

From the repository root, install the dependencies in a Python 3.11 or later environment and run the demo.

```sh
python -m pip install -r requirements.txt
python Code/demo.py
```

The demo uses a synthetic seven-day load curve. It trains through the Flask API and prints the following 24 hourly forecasts through the prediction API. You can run it without credentials or a PostgreSQL instance.

## Connect the scheduled workflow

1. Run [Code/schema.sql](Code/schema.sql) in PostgreSQL. Start the services in separate terminals with `python Code/model_api.py`, `python Code/daily_data_api.py`, and `python Code/prediction_api.py`. The services default to ports 5000, 5001, and 5002 on localhost.
2. Set `LOAD_DATA_PATH` and `GENERATION_DATA_PATH` to the source CSVs. Both use an `Hour` column in month/day/year format with an hourly time. Load data uses `Actual_Total_Load_MW` and optionally `Day_Ahead_Total_Load_MW`. Generation fields follow the mapping in the **Generation** node.
3. Import [Code/Main.json](Code/Main.json) in n8n. Select your PostgreSQL, OpenRouter, Gmail, and Telegram credentials. Set the email address and Telegram chat ID. Update the four localhost URLs if n8n operates in another trusted environment. These services should stay on a private network.
4. Run the ingestion nodes once to populate load history, then execute the retraining branch to store a model before running the complete daily pipeline. Training needs at least 24 matched same-hour pairs from successive days. The daily prediction needs 24 consecutive hourly readings.

The forecast uses hour, weekday, month, and the measured load from the same hour on the preceding day. The APIs interpret naive timestamps as UTC. The workflow retrains with the selected history without automatically comparing accuracy or deciding whether to promote a model.

Models now use XGBoost UBJSON under the existing Base64 API field. Run the retraining branch to create a new model if the database holds an older serialized artifact. [XGBoost model IO](https://xgboost.readthedocs.io/en/stable/tutorials/saving_model.html)

## Sample output

The [output gallery](Output/) shows the reporting flow and example delivery. The forecast values produced by `Code/demo.py` are generated from synthetic data.

## Verification

The credential-free Flask demo trains on a synthetic seven-day load series and emits a complete 24-hour forecast.

## Repository map

| Path | Purpose |
| --- | --- |
| [`Code/demo.py`](Code/demo.py) | Local demo |
| [`Code/schema.sql`](Code/schema.sql) | Database definitions |
| [`Code/Main.json`](Code/Main.json) | n8n workflow |
| [`Output/`](Output/) | Report previews |

## Scope

The automated schedule requires PostgreSQL, data feeds, and reporting credentials. The demo establishes reproducibility with synthetic data.
