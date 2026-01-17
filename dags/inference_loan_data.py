from datetime import timedelta, datetime, timezone
from airflow.sdk import DAG, task
from scripts.loan_inference import get_inference_data, get_last_model, inference, get_last_request_date
import pendulum


def get_dates(**context):
    end_date = context['logical_date']
    start_date = end_date - timedelta(minutes=30)
    return {
        'start_date':  start_date,
        'end_date': end_date
    }


with DAG(
    dag_id = "loan_inference",
    tags=["inference", "models"],
    start_date=datetime(2026, 1, 16, 10, 0, 0, tzinfo=pendulum.timezone('UTC')),
    schedule="*/30 * * * *"
) as dag:
    
    @task.branch
    def check_last_date(**context):
        dates = get_dates(**context)
        start_date =  dates['start_date']
        last_date = get_last_request_date().replace(tzinfo=timezone.utc)

        if start_date > last_date:
            return 'skip_extract'
        else:
            return 'get_inference_data_task'
        

    @task 
    def skip_extract():
        print('No new data')


    @task
    def get_inference_data_task(**context):
        dates = get_dates(**context)
        return get_inference_data(dates['start_date'], dates['end_date'])
    
    @task 
    def get_last_model_task():
        return get_last_model()
    
    @task.branch
    def check_data(conf: dict | None):
        if conf: 
            return 'inference_task'
        return 'skip_task'
    
    
    @task 
    def skip_inference_task():
        print('model doesn''t exist')
    
    @task 
    def inference_task(data_path, conf: dict):
        inference(data_path, conf['model_path'], conf['model_guid'])
    

    check_date = check_last_date()
    skip_by_date = skip_extract()
    inf_data = get_inference_data_task()
    check_date >> [inf_data, skip_by_date] 
    
    last_model = get_last_model_task()
    inf_data >> last_model

    check_model = check_data(last_model)
    skip_by_model = skip_inference_task()
    inf = inference_task(inf_data, last_model)
    check_model >> [skip_by_model, inf]