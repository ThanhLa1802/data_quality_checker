
# AI Data Quality Pipeline with Apache Airflow

This project implements an **ETL + AI Data Quality pipeline** using **Apache Airflow**, designed to perform:

- Data cleaning  
- Schema validation  
- Anomaly detection using machine learning  
- HTML report generation  
- Uploading results to AWS S3  

---

## Architecture Overview

```
                     ┌──────────────────────┐
                     │      User Upload     │
                     └──────────┬───────────┘
                                │ (CSV)
                                ▼
                        ┌──────────────┐
                        │     S3       │
                        └──────┬───────┘
                               │
                               ▼
                   ┌─────────────────────┐
                   │ Apache Airflow DAG  │
                   └─────────────────────┘
                       │       │        │
      ┌────────────────┘       │        └─────────────────┐
      ▼                        ▼                          ▼
 Clean Data             Validate Schema         Detect Anomalies (AI)
 (clean.py)             (validate.py)           (anomaly.py – sklearn)
      │                        │                          │
      └──────────────┬────────┴──────────┬───────────────┘
                     ▼                   ▼
             Generate HTML Report    Save JSON Summary
                (report.py)             (utils)
                     │
                     ▼
                Upload to S3
                (utils/s3.py)
```

---

## Directory Structure

```
app/
 ├── api/
 │    ├── main.py (create API upload to S3)
 ├── etl/
 │    ├── clean.py
 │    ├── validate.py
 │    ├── anomaly.py
 │    ├── report.py
 │    └── utils.py
 └── utils/
      └── s3.py
dags/
 └── data_quality.py
docker-compose.yml
```

---

## Run the System with Docker

### 0. Run API upload data to s3 bucket
```bash
curl.exe -X POST "http://localhost:8000/upload" -F "file=@test.csv"
```
### 1. Initialize Airflow DB

```bash
docker-compose run --rm webserver airflow db init
```

### 2. Create Admin User

```bash
docker-compose run --rm webserver airflow users create \
  --username admin \
  --firstname Admin \
  --lastname User \
  --role Admin \
  --email admin@example.com \
  --password 123456
```

### 3. Start Airflow

```bash
docker-compose up -d
```

Access Airflow UI:  
http://localhost:8080  
User: `admin`  
Pass: `123456`

---

## AI Anomaly Detection

The project uses **IsolationForest** from scikit-learn to detect:

- Outliers  
- Strange patterns in numerical columns  
- Irregular behaviors  

Returns:

```json
{
  "anomalies_count": 3,
  "anomaly_rows": [...],
  "score_mean": -0.43
}
```

---

## HTML Report

Automatically generated using:

```
app/etl/report.py
```

Includes:

- Summary statistics  
- Validation errors  
- Anomaly detection insights  
- Download links  

---

## Upload to S3

```
app/utils/s3.py
```

Handles:

- Downloading input files  
- Uploading output reports & JSON summaries  

---

## Future Improvements

- Integrate chatbot to explain validation errors  
- Retrain anomaly model from real datasets  
- Add PDF report export  
- Send notifications via Slack/Telegram  
