from uuid import uuid4
from pathlib import Path
import pandas as pd
from airflow.models import Variable
from catboost import CatBoostClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, recall_score, precision_score, f1_score
from scripts import utils
import optuna


def get_model_metrics(X, y, model: CatBoostClassifier, dataset_type="train"):
    y_pred = model.predict(X)
    return pd.DataFrame(
        {
            "selection": [dataset_type],
            "accuracy": [accuracy_score(y, y_pred)],
            "precision": [precision_score(y, y_pred)],
            "recall": [recall_score(y, y_pred)],
            "f1": [f1_score(y, y_pred)],
        }
    )


def fit_model(config: dict):

    df = pd.read_pickle(config["file_path"])
    target = "status"
    x_features = df.columns.drop([target])
    train, test = train_test_split(
        df, train_size=0.7, test_size=0.3, stratify=df[target]
    )
    valid, train = train_test_split(
        test, train_size=0.5, test_size=0.5, stratify=test[target]
    )

    CONFIG = Variable.get("FIT_CONFIG", deserialize_json=True)

    def objective(trial):
        learning_rate = trial.suggest_float("learning_rate", 1e-3, 2e-3)
        bagging_temperature = trial.suggest_int("bagging_temperature", 1, 30)
        l2_leaf_reg = trial.suggest_int("l2_leaf_reg", 1, 20)
        random_strength = trial.suggest_float("random_strength", 0.1, 2)

        model = CatBoostClassifier(
            allow_writing_files=False,
            max_depth=CONFIG["max_depth"],
            n_estimators=CONFIG["n_estimators"],
            random_state=CONFIG["random_state"],
            cat_features=config['cat_cols'],
            learning_rate=learning_rate,
            bagging_temperature=bagging_temperature,
            l2_leaf_reg=l2_leaf_reg,
            random_strength=random_strength,
            verbose=0,
        )

        model.fit(train[x_features], train[target])
        y_pred = model.predict(valid[x_features])
        f1 = f1_score(valid[target], y_pred)
        return f1

    study = optuna.create_study(direction="maximize", study_name="loan_study")
    study.optimize(objective, n_trials=CONFIG["n_trials"])
    bp = study.best_trial.params

    model_bp = CatBoostClassifier(
        allow_writing_files=False,
        max_depth=CONFIG["max_depth"],
        n_estimators=CONFIG["n_estimators"],
        random_state=CONFIG["random_state"],
        learning_rate= bp['learning_rate'],
        bagging_temperature=bp['bagging_temperature'],
        l2_leaf_reg=bp['l2_leaf_reg'],
        cat_features=CONFIG['cat_cols'],
        random_strength=bp['random_strength'],
        verbose=0,
    )
 
    model_bp.fit(train[x_features], train[target])

    metrics = pd.concat(
        [
            get_model_metrics(
                train.drop([target], axis=1), train[target], model_bp, "train"
            ),
            get_model_metrics(
                valid.drop([target], axis=1), valid[target], model_bp, "valid"
            ),
            get_model_metrics(test.drop([target], axis=1), test[target], model_bp, "test"),
        ]
    )
    model_guid = uuid4()
    metrics["model_guid"] = model_guid
    utils.pandas_to_sql(metrics, "model_metrics")
    model_bp.save_model(Path(__file__).parents[2] / "models" / f"loan_{model_guid}")
