# HerdLogix Cold-Chain Automation

A lightweight Python portfolio project for monitoring refrigerated dairy transport. It demonstrates simulated IoT ingestion, validation, SQLite persistence, analytics, excursion detection, rule-based alerts, trend forecasting, automated tests, and a Streamlit dashboard.

> **Important:** This is an educational prototype using simulated sensor readings. It is not a certified food-safety monitoring system. The risk labels and forecasts are demonstration heuristics, not validated operational or regulatory decisions.

## Features

- Simulated temperature and humidity sensors for a small vehicle fleet
- Sensor payload validation
- SQLite database with indexed readings and truck metadata
- CSV export for portability
- Data quality checks and fleet summaries
- Temperature excursion analysis, with a configurable reading-gap rule
- Latest-reading alerts written to a log
- Five-minute linear trend projection using recent readings
- Streamlit dashboard with filters, metrics, charts and downloads
- Unit tests for validation, persistence, analytics, excursion detection and forecasting

## Requirements

- Python 3.10 or newer
- VS Code (recommended)

The project is intentionally lightweight. It does not require Docker, Kubernetes or a virtual machine.

## Setup (Windows PowerShell)

Open the project folder in VS Code, then run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

## Run the simulator

From the project root:

```powershell
python -m src.main
```

By default, it generates 15 cycles across three simulated trucks (45 readings), with a two-second real-time pause between cycles. For demonstration purposes, each cycle advances the simulated sensor clock by one minute, allowing trend analysis without waiting 15 real minutes. For a faster run:

```powershell
python -m src.main --cycles 5 --interval 0
```

The database is created at `data/herdlogix.db`; sensor readings are also appended to `data/sensor_readings.csv`.

## Run analytics and monitoring

```powershell
python -m src.analytics.reports
python -m src.monitoring.monitoring_report
python -m src.prediction.prediction_report
```

Generated reports are saved in `data/`.

## Launch the dashboard

```powershell
streamlit run dashboard/app.py
```

Streamlit prints a local URL (normally `http://localhost:8501`). Open it in your browser.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Project layout

```text
Herdlogix-ColdChain-Automation/
├── dashboard/
│   └── app.py
├── data/                 # generated CSV and SQLite files
├── logs/                 # generated alert log
├── src/
│   ├── analytics/
│   ├── database/
│   ├── fleet/
│   ├── monitoring/
│   ├── prediction/
│   └── sensors/
├── tests/
├── .gitignore
├── requirements.txt
└── README.md
```

## Data model

- `trucks`: truck ID, route name and configured maximum safe temperature
- `sensor_readings`: timestamp, truck ID, temperature and humidity

Each reading references a registered truck. SQLite foreign-key enforcement is enabled for each connection.

## Design notes and limitations

1. The simulator uses random readings; it does not model real refrigeration physics or realistic failure progression.
2. A temperature above the configured limit is retained as a valid observation and classified as an excursion. It is not discarded as bad data.
3. Excursion duration is the interval between observed breach readings, not proof of continuous exposure. Missing transmissions create uncertainty.
4. Risk categories are transparent demonstration rules, not validated food-safety classifications.
5. The forecasting module fits a straight line to recent readings. It is a baseline trend projection, not a trained or validated machine-learning model.
6. CSV and SQLite writes are performed separately. SQLite is the primary structured store; a production system should use a durable outbox or another transaction-safe export process.
7. For real deployments, add calibrated hardware, authentication, secure transport, device identity, alert delivery, audit trails, retention policies, monitoring, and validation against applicable food-safety requirements.
