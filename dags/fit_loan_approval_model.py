from airflow.sdk import DAG, task
import pandas as pd
from datetime import datetime
from scripts.loan_model_data import get_loan_dataset, prep_loan_dataset
from scripts.loan_model_data import prep_loan_dataset
from scripts.loan_model_fit import fit_model

with DAG(
        dag_id='fit_loan_model',
        tags=['fitting', 'models'],
        start_date=datetime(year=2025, month=1, day=16),
        schedule='0 0 16 */1 *'
) as dag:
    @task
    def get_dataset_task():
        path = get_loan_dataset()
        print(path)
        return path
    

    @task.branch
    def check_dataset_task(path):
        df = pd.read_pickle(path)

        if df.shape[0] > 0:
            return 'preproc_data'
        else:
            return 'skip_fitting'


    @task
    def preproc_data(path: str):
        return prep_loan_dataset(path)


    @task
    def skip_fitting():
        print('Skip fitting due to empty dataset')


    @task 
    def fit_model_task(config: dict):
        fit_model(config)
    
    get_data = get_dataset_task()
    
    check_result = check_dataset_task(get_data)
    
    preproc = preproc_data(get_data)  
    skip_task = skip_fitting()
    
    fit_task = fit_model_task(preproc)
    
    check_result >> [preproc, skip_task]
    
    preproc >> fit_task