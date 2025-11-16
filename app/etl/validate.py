import re
import pandas as pd

def validate_data(df: pd.DataFrame) -> dict:
    """
    Return a summary of data quality issues
    """
    report = {}

    # Missing values
    report['missing_values'] = df.isnull().sum().to_dict()

    # Type mismatch / invalid values
    report['invalid_values'] = {}

    # Age check (>=0)
    if 'age' in df.columns:
        invalid_age = df[df['age'] < 0]
        report['invalid_values']['age'] = invalid_age.index.tolist()

    # Email format check
    if 'email' in df.columns:
        invalid_email_idx = df[~df['email'].str.match(r"^[\w\.-]+@[\w\.-]+\.\w+$")].index.tolist()
        report['invalid_values']['email'] = invalid_email_idx

    # Summary: total rows with any issue
    total_issues = set()
    for v in report['invalid_values'].values():
        total_issues.update(v)
    report['total_rows_with_issues'] = len(total_issues)

    return report
