from airflow.models import Variable
from db_handler.model.user_loan_request import UserLoanRequest
from sqlalchemy import insert, create_engine
from random import randint, choice
from scripts.utils import get_data_from_db, insert_row_db
from airflow.sdk import DAG, task 
from datetime import datetime
import pendulum


with DAG(
    dag_id='generate_user_request',
    tags=['generator'],
    start_date=datetime(2026, 1, 16, 10, 0, 0, tzinfo=pendulum.timezone('UTC')),
    schedule="*/5 * * * *",  
    catchup=False,
    max_active_runs=1,
    
) as  dag:
    @task
    def get_user():
        user_id = randint(1, 45_000)
        stmt = f"""
            select user_id, annual_income
            from users u 
            inner join userinfos ui on ui.user_id = u.id 
            where u.id = {user_id}
        """
        user = get_data_from_db(stmt)
        return user
    
    @task.branch
    def check_user(user):
        if not user.shape[0]:
            return 'skip_generate'
        else:
            return 'generate_loan_task'

    @task
    def generate_loan_task(user):
        intent = [
            "personal", "education", "medical", "venture", "homeimprovement", "debtconsolidation"
        ]
        loan_amnt = randint(500, 30_000)
        stmt = insert(UserLoanRequest).values(
            user_id=int(user.iloc[0]['user_id']),
            loan_amount=loan_amnt,
            loan_intent=choice(intent),
            loan_percent_income= round(loan_amnt / user.iloc[0]["annual_income"], 2)
        )
        insert_row_db(stmt)
    
    @task
    def skip_generate():
        print('User doesn''t exist')
    
    user = get_user()
    check_result = check_user(user)
    
    skip_task = skip_generate()
    gen_request = generate_loan_task(user)

    check_result >> [skip_task, gen_request]

