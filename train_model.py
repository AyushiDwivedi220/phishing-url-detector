import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier

# Load dataset
data = pd.read_csv("phishing.csv")

# Features = all columns except "class" and "Index"
X = data.drop(["class", "Index"], axis=1)

# Labels = "class"
y = data["class"]

# Train test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train model
print("Training model...")
model = GradientBoostingClassifier()
model.fit(X_train, y_train)

# Evaluate
score = model.score(X_test, y_test)
print("Model accuracy:", score)

# Save model
with open("finalized_model.sav", "wb") as f:
    pickle.dump(model, f)

print("Model saved as finalized_model.sav")
