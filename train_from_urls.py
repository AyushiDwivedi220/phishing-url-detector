# train_from_urls.py
import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier
from feature import FeatureExtraction
from tqdm import tqdm
import time

df = pd.read_csv("urls_labels.csv")   # make sure file exists
urls = df["url"].tolist()
labels = df["label"].tolist()

X = []
y = []

print("Extracting features from URLs (this may take a few minutes)...")
for url, label in tqdm(zip(urls, labels), total=len(urls)):
    try:
        fe = FeatureExtraction(url)
        feats = fe.getFeaturesList()
        if len(feats) == 30:
            X.append(feats)
            y.append(label)
        else:
            # pad/truncate if needed
            feats = (feats + [0]*30)[:30]
            X.append(feats)
            y.append(label)
    except Exception as e:
        # if extraction fails, append neutral features
        X.append([0]*30)
        y.append(label)
    time.sleep(0.5)  # be kind to remote servers

X = np.array(X)
y = np.array(y)

print("Training model on extracted features...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = GradientBoostingClassifier()
model.fit(X_train, y_train)

acc = model.score(X_test, y_test)
print("Accuracy on small test set:", acc)

with open("finalized_model.sav", "wb") as f:
    pickle.dump(model, f)

print("Saved model as finalized_model.sav")
