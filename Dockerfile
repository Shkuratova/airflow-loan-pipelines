FROM apache/airflow:3.1.2

COPY requirements.txt /
RUN pip install  -r /requirements.txt