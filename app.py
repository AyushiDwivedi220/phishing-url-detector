# importing required libraries

from flask import Flask, request, render_template
import numpy as np
import pickle
from feature import FeatureExtraction
import warnings
warnings.filterwarnings('ignore')

# Load model
file = open("finalized_model.sav", "rb")
gbc = pickle.load(file)
file.close()

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":

        url = request.form["url"]

        # Extract features
        obj = FeatureExtraction(url)
        x = np.array(obj.getFeaturesList()).reshape(1, 30)

        # Predictions
        y_pred = gbc.predict(x)[0]
        y_pro = gbc.predict_proba(x)[0]

        prob_safe = y_pro[0]      # class 0
        prob_phish = y_pro[1]     # class 1

        # xx = probability of SAFE, because original JS expects SAFE %
        xx = prob_safe  

        return render_template('index.html', xx=xx, url=url)

    # initial load → no prediction
    return render_template("index.html", xx=-1, url="")

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
