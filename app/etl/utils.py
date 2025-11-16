import pandas as pd
from .clean import clean_data
from .validate import validate_data
from .anomaly import detect_anomalies

def run_etl(file_path: str) -> dict:
    df = pd.read_csv(file_path)
    df_clean = clean_data(df)
    report = validate_data(df_clean)

    # Detect anomalies
    anomalies = detect_anomalies(df_clean)
    report['anomalies'] = anomalies.index.tolist()  # chỉ số dòng bị anomaly

    # Quality score (simple)
    total_rows = len(df_clean)
    issues = set(report.get('anomalies', []))
    for v in report.get('invalid_values', {}).values():
        issues.update(v)
    report['quality_score'] = round(1 - len(issues)/total_rows, 2)

    return report
