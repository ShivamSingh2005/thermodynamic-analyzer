# High-Throughput Async Thermodynamic State Analyzer

A distributed system for analyzing psychrometric properties of moist air at industrial scale.

## What it does

Accepts large CSV files containing sensor readings (Temperature, Pressure, Relative Humidity) from industrial IoT sensors and computes exact thermodynamic properties:

- Specific Enthalpy (h) in kJ/kg
- Specific Entropy (s) in kJ/kg·K
- Humidity Ratio (ω) in kg/kg
- Dew Point Temperature (°C)
- Wet Bulb Temperature (°C)
- Specific Volume (m³/kg)
- Dynamic Viscosity (Pa·s)

## Architecture

React Dashboard → Node.js API → Redis Queue → Python Workers

- **React** — drag and drop upload, live progress tracking, charts
- **Node.js** — async API gateway, never blocks, returns 202 immediately
- **Redis** — job queue, competing consumers pattern, BLPOP atomic ops
- **Python** — exact thermodynamic math from scratch, no approximations

## Benchmark Results

| Workers | Time (100k records) | Rate |
|---------|--------------------:|-----:|
| 1       | 34.2s               | 2,923 rec/s |
| 2       | 18.9s               | 5,291 rec/s |
| 3       | 9.5s                | 10,526 rec/s |
| 4+      | diminishing returns | — |

Optimal: 3 workers on development hardware.

## How to run

### Requirements
- Docker Desktop only

### Steps

```bash
git clone https://github.com/YOURNAME/thermodynamic-analyzer.git
cd thermodynamic-analyzer
docker compose up --build
```

Open `http://localhost` in your browser.

## How to generate test data

```bash
python generate_data.py
```

Change `NUM_ROWS` in the file to generate any amount of data.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite, Recharts |
| API Gateway | Node.js 20, Express |
| Message Broker | Redis 7 |
| Workers | Python 3.11 |
| Math Engine | Pure Python, NumPy |
| Infrastructure | Docker, Docker Compose |

## Key Engineering Decisions

- **SimpleWorker over Worker** — RQ's default Worker uses os.fork() which is unavailable on Windows
- **BLPOP for atomic job grabbing** — prevents duplicate processing across multiple workers
- **202 Accepted** — API never waits for computation, always responds immediately
- **SCAN over KEYS** — Redis SCAN does not block for large datasets
- **Bisection method** — used for dew point and wet bulb temperature calculations where no direct formula exists