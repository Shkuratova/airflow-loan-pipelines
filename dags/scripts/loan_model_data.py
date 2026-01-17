import pandas as pd 
from pathlib import Path
from datetime import  datetime
from scripts import utils 


def get_loan_dataset():

    query = '''
    with credit_hist as (
    select user_id, (Now()::date - MIN(date_created)::date)::integer / 365 as credit_history_length
    from user_loan_requests
    GROUP BY user_id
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
        SELECT ulr.user_id, loan_amount, loan_intent, loan_percent_income, status
        FROM user_loan_requests ulr
        inner join (
            select user_id, max(date_created) as last_date 
            from user_loan_requests 
            WHERE date_closed iS NOT NULL
         GROUP BY user_id
        ) t on t.user_id = ulr.user_id and t.last_date = ulr.date_created
    )
    select 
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
    inner join previous_default pd on pd.user_id = lr.user_id;;
                '''


    df = utils.get_data_from_db(query)
    path = utils.get_path('loan_data')
    df.to_pickle(path)
    return str(path)



def prep_loan_dataset(path):
    df = pd.read_pickle(path)

    #cols
    cols = df.columns.drop('status')
    cat_cols = [col for col in cols if df[col].dtype == 'object']
    num_cols = cols.difference(cat_cols)

    #fillna
    for col in num_cols:
        df[col] = df[col].fillna(df[col].mean())

    df['previous_loan_default'] = df['previous_loan_default'].fillna('NO')
    df.dropna(subset=['status'], inplace=True)

    target = 'status'
    df[target] = df[target].apply(lambda x: 1 if x == 'accepted' else 0)


    # save df
    path = utils.get_path('prep_loan_data')
    df.to_pickle(path)
    return {'file_path': str(path), 'cat_cols': cat_cols}


