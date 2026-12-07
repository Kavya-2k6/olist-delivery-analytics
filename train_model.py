import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score

df = pd.read_csv("model_data.csv")

# Features: only things known at purchase time
feature_cols = ["n_items", "total_price", "total_freight",
                "total_weight_g", "promised_days", "same_state"]
X = df[feature_cols]
y = df["is_late"]

# Split: 80% train, 20% test. random_state makes the split repeatable.
# stratify keeps the late rate the same in both sets.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# class_weight="balanced" helps the model pay attention to the rare late orders
model = LogisticRegression(max_iter=1000, class_weight="balanced")
model.fit(X_train, y_train)

pred = model.predict(X_test)

print("Training orders:", len(X_train))
print("Test orders:", len(X_test))
print("Test late rate:", round(y_test.mean() * 100, 2), "%")
print()
print("Accuracy:", round(accuracy_score(y_test, pred) * 100, 2), "%")
print("Precision:", round(precision_score(y_test, pred) * 100, 2), "%")
print("Recall:", round(recall_score(y_test, pred) * 100, 2), "%")
print()
print("Baseline (always on time) accuracy:",
      round((1 - y_test.mean()) * 100, 2), "%")