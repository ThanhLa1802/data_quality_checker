import pandas as pd

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Data cleaning:
    - Remove duplicate rows
    - Fill or mark missing values
    - Normalize column types if possible
    """
    # Remove duplicates
    df = df.drop_duplicates()

    # Fill missing age with -1 (placeholder)
    if 'age' in df.columns:
        df['age'] = df['age'].fillna(-1)

    # Fill missing strings with empty string
    for col in df.select_dtypes(include='object').columns:
        df[col] = df[col].fillna('')

    # Optional: normalize email to lowercase
    if 'email' in df.columns:
        df['email'] = df['email'].str.lower()

    return df
