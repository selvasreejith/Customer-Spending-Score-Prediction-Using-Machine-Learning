import pandas as pd
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

# Load dataset
df = pd.read_csv("customer_spending_dataset.csv")

# Encode Gender
df["Gender"] = df["Gender"].map({"Male": 0, "Female": 1})

# Convert target into CLASS (IMPORTANT FIX)
df["Spending_Score"] = pd.cut(
    df["Spending_Score"],
    bins=[0, 33, 66, 100],
    labels=[0, 1, 2]
)

# Features & target
X = df.drop(["Spending_Score", "CustomerID"], axis=1)
y = df["Spending_Score"].astype(int)

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Model
model = RandomForestClassifier()
model.fit(X_train, y_train)

# Save model
pickle.dump(model, open("model.pkl", "wb"))

print("Model trained and saved successfully!")