from scripts.utils import get_data_from_db
from scripts import utils
from pathlib import Path
import pandas as pd 
from catboost import CatBoostClassifier
from airflow.models import Variable


def get_last_request_date():
    stmt = '''
        select max(date_created)
        from user_loan_requests
        where status = 'processed';
    '''
    last_date = utils.get_one_or_none(stmt)
    return last_date


def get_inference_data(date_start, date_end):

    stmt = f"""
    with credit_hist as (
    select user_id, (Now()::date - MIN(date_created)::date)::integer / 365 as credit_history_length
    from user_loan_requests
    group by user_id
    ),
    previous_default as (
    select ul.user_id, loan_int_rate,
    (case when date_closed <= date_due then 'NO' else 'YES'  end) as previous_loan_default
    from user_loan ul
    inner join (
        select user_id, max(date_created) as last_date
        from user_loan 
        GROUP BY user_id
    ) t on t.user_id = ul.user_id and t.last_date = ul.date_created
    ),
    user_info as (
        SELECT 
    users.id, 
    (Now()::date - birth_date)::integer / 365 as person_age,
    gender, annual_income, emp_exp, credit_score, home_ownership, education
    FROM users
    inner join userinfos uf on uf.user_id = users.id
    ),
    last_request as (
        SELECT id, ulr.user_id as user_id, loan_amount, loan_intent, loan_percent_income, status
        FROM user_loan_requests ulr 
        WHERE status = 'processed' and date_created between '{date_start}' and '{date_end}'
    )
    select lr.user_id as user_id,
            lr.id as loan_request_id,
            person_age,
            gender as person_gender, 
            education as person_education,
            home_ownership as person_home_ownership,
            emp_exp as person_emp_exp,
            annual_income as person_annual_income, 
            credit_score, 
            previous_loan_default,
            loan_int_rate,
            loan_intent, 
            loan_percent_income,
            loan_amount,
           status 
     from last_request lr
    inner join user_info uf on uf.id = lr.user_id
    inner join credit_hist ch on ch.user_id = lr.user_id
    inner join previous_default pd on pd.user_id = lr.user_id;"""
    df = utils.get_data_from_db(stmt)
    path = utils.get_path("loan_inference_data")
    df.to_pickle(path)
    return str(path)


def get_last_model():
    stmt = '''
        select model_guid 
        from model_metrics 
        where date_created = (select max(date_created) from model_metrics)
        limit 1;
    '''
    model_guid = utils.get_one_or_none(stmt)
    if model_guid:
        models = [file for file in (Path(__file__).parents[2] / 'models').iterdir() if model_guid in file.name]
        if len(models):
            return {"model_path": str(models[0]), "model_guid": model_guid} 
        print(f'file with model {model_guid} doesn''t exist')

    print('no models')
    

def inference(data_path, model_path, model_guid):
    df = pd.read_pickle(data_path)
    if not df.shape[0]:
        return 
    
    model = CatBoostClassifier()
    model.load_model(model_path)
    CONFIG = Variable.get("FIT_CONFIG", deserialize_json=True)
    cat_cols = CONFIG['cat_cols']
    y_pred = model.predict_proba(df[model.feature_names_])
    inf_df = pd.DataFrame({ 
        'user_id': df['user_id'],
        'loan_request_id':df['loan_request_id'],
        'prob': y_pred[:, 1],
    })
    inf_df['model_guid'] = model_guid
    utils.pandas_to_sql(inf_df, 'loan_predictions')
