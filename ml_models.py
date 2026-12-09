
import os
import joblib
import pandas as pd

from sklearn.model_selection import GroupShuffleSplit
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)


# Load dataset
DATA_PATH = "data/processed_supply_chain.csv"
MODEL_PATH = "models/delivery_risk_model.pkl"

df = pd.read_csv(DATA_PATH)

TARGET = "Late_delivery_risk"
ACTUAL_TARGET = "Is Late"
GROUP_COLUMN = "Order Id"


# Define features
FEATURES = [
    "Days for shipment (scheduled)",
    "Category Name",
    "Customer Segment",
    "Department Name",
    "Market",
    "Order Region",
    "Order Country",
    "Order Item Discount Rate",
    "Order Item Product Price",
    "Order Item Quantity",
    "Sales",
    "Order Item Total",
    "Product Name",
    "Product Price",
    
    "Order Year",
    "Order Month",
    "Order DayOfWeek"
]


# Validate required columns
required_columns = FEATURES + [
    TARGET,
    ACTUAL_TARGET,
    GROUP_COLUMN
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")


# Remove rows with missing target values
df[TARGET] = pd.to_numeric(df[TARGET], errors="coerce")
df[ACTUAL_TARGET] = pd.to_numeric(
    df[ACTUAL_TARGET], errors="coerce"
)

df = df.dropna(
    subset=[TARGET, ACTUAL_TARGET, GROUP_COLUMN]
).copy()


# Separate features and targets
X = df[FEATURES]

y = df[TARGET].astype(int)

y_actual = df[ACTUAL_TARGET].astype(int)

groups = df[GROUP_COLUMN]


# Verify target consistency within each order
target_consistency = df.groupby(GROUP_COLUMN)[TARGET].nunique()

if (target_consistency > 1).any():
    raise ValueError("Inconsistent risk labels found within orders.")


# Identify feature types
categorical_features = X.select_dtypes(
    include=["object", "category"]
).columns.tolist()

numerical_features = [
    col for col in FEATURES
    if col not in categorical_features
]


# Preprocessing
numeric_pipeline = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median"))
])

categorical_pipeline = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_pipeline, numerical_features),
        ("cat", categorical_pipeline, categorical_features)
    ]
)


# Group-based train-test split
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

train_indices, test_indices = next(
    splitter.split(X, y, groups=groups)
)

X_train = X.iloc[train_indices]
X_test = X.iloc[test_indices]

y_train = y.iloc[train_indices]
y_test = y.iloc[test_indices]

y_actual_test = y_actual.iloc[test_indices]

train_groups = groups.iloc[train_indices]
test_groups = groups.iloc[test_indices]


# Verify group separation
overlap = set(train_groups).intersection(set(test_groups))

if overlap:
    raise ValueError("Order ID overlap detected!")


print("\n========== DATA SPLIT DETAILS ==========")

print("Training rows:", len(X_train))
print("Testing rows:", len(X_test))

print("Training unique orders:", train_groups.nunique())
print("Testing unique orders:", test_groups.nunique())

print("Overlapping Order IDs:", len(overlap))

print(
    "Training target rate:",
    round(y_train.mean() * 100, 2), "%"
)

print(
    "Testing target rate:",
    round(y_test.mean() * 100, 2), "%"
)


# Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=15,
    min_samples_split=5,
    random_state=42,
    n_jobs=-1,
    class_weight="balanced"
)


# Complete pipeline
pipeline = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("classifier", model)
])


# Train model
print("\n========== MODEL TRAINING ==========")

pipeline.fit(X_train, y_train)

print("Model training completed!")


# Generate predictions
y_pred = pipeline.predict(X_test)


# Evaluation against dataset risk labels
print("\n========== EVALUATION: DATASET RISK LABEL ==========")

print(
    "Accuracy:",
    round(accuracy_score(y_test, y_pred) * 100, 2), "%"
)

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        y_pred,
        zero_division=0
    )
)

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))


# Evaluation against actual delivery outcomes
print("\n========== EVALUATION: ACTUAL LATE DELIVERY ==========")

print(
    "Accuracy:",
    round(
        accuracy_score(y_actual_test, y_pred) * 100,
        2
    ), "%"
)

print("\nClassification Report:")
print(
    classification_report(
        y_actual_test,
        y_pred,
        zero_division=0
    )
)

print("\nConfusion Matrix:")
print(confusion_matrix(y_actual_test, y_pred))


# Compare risk labels with actual outcomes in test set
agreement = (
    y_test.reset_index(drop=True)
    == y_actual_test.reset_index(drop=True)
).mean() * 100

print("\n========== TEST SET LABEL AGREEMENT ==========")

print("Risk label and actual outcome agreement:",
      round(agreement, 2), "%")


# Feature importance
feature_names = (
    pipeline.named_steps["preprocessor"]
    .get_feature_names_out()
)

importances = (
    pipeline.named_steps["classifier"]
    .feature_importances_
)

importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importances
})

importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)

print("\n========== TOP 10 FEATURE IMPORTANCE ==========")

print(importance_df.head(10).to_string(index=False))


# Save model
os.makedirs("models", exist_ok=True)

joblib.dump(pipeline, MODEL_PATH)

print("\nModel saved successfully!")
print("Saved at:", MODEL_PATH)
