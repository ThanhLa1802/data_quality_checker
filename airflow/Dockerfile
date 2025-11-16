FROM apache/airflow:2.7.1

# Chuyển sang user airflow
USER airflow

# Cài pip mới và package
RUN python -m pip install --upgrade pip setuptools wheel

# Cài các package Python
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Thiết lập PATH cho các package cài --user
ENV PATH=/home/airflow/.local/bin:$PATH
# Thiết lập PYTHONPATH để bao gồm thư mục app
ENV PYTHONPATH=/opt/airflow:/opt/airflow/app:$PYTHONPATH
