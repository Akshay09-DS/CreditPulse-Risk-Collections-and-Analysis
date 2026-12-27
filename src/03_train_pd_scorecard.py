"""Train and evaluate the borrower probability-of-default model."""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


NUMERIC_FEATURES = [
    "income",
    "age_years",
    "employment_years",
    "estimated_ead_inr",
]
CATEGORICAL_FEATURES = [
    "income_type",
    "education",
    "housing",
    "own_car",
    "own_realty",
]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    exports_directory = project_root / "data" / "exports"
    input_path = exports_directory / "borrower_risk_table.csv"
    model_path = project_root / "models" / "pd_scorecard.joblib"
    scored_path = exports_directory / "scored_borrowers.csv"

    df = pd.read_csv(input_path)
    X = df[FEATURES]
    y = df["is_bad"]

    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", numeric_pipeline, NUMERIC_FEATURES),
            ("categorical", categorical_pipeline, CATEGORICAL_FEATURES),
        ]
    )
    pipe = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=150,
                    max_depth=8,
                    class_weight="balanced",
                    random_state=42,
                ),
            ),
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )
    pipe.fit(X_train, y_train)

    y_pred = pipe.predict(X_test)
    y_test_proba = pipe.predict_proba(X_test)[:, 1]
    print(classification_report(y_test, y_pred))
    print(f"ROC AUC: {roc_auc_score(y_test, y_test_proba):.4f}")

    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipe, model_path)

    df["predicted_pd"] = pipe.predict_proba(X)[:, 1]
    df.to_csv(scored_path, index=False)
    print(f"Saved model to {model_path}")
    print(f"Saved scored borrowers to {scored_path}")


if __name__ == "__main__":
    main()
