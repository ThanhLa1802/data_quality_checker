import pandas as pd
from sklearn.ensemble import IsolationForest

def detect_anomalies(df: pd.DataFrame, numeric_cols=None, contamination=0.05):
    """
    Return DataFrame with anomaly scores and indices
    """
    if numeric_cols is None:
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()

    if not numeric_cols:
        return pd.DataFrame()  # no numeric data

    model = IsolationForest(contamination=contamination, random_state=42)
    model.fit(df[numeric_cols])
    scores = model.decision_function(df[numeric_cols])
    preds = model.predict(df[numeric_cols])  # -1: anomaly, 1: normal

    df_result = df.copy()
    df_result['anomaly_score'] = scores
    df_result['anomaly'] = preds  # -1 = anomaly
    anomalies = df_result[df_result['anomaly'] == -1]

    return anomalies
