from flask import Flask, render_template, request
import pandas as pd
import random
import numpy as np

app = Flask(__name__)

df = pd.read_csv("Traffic.csv", skipinitialspace=True, encoding="utf-8-sig")

df["Time"] = df["Time"].astype(str)
df["Date"] = df["Date"].astype(str)

df["Hour"] = pd.to_datetime(df["Time"], format="%I:%M:%S %p").dt.hour

@app.route("/", methods=["GET", "POST"])
def index():

    prediksi = None
    mean_val = None
    min_val = None
    max_val = None
    kategori = None
    confidence = None
    simulasi = []

    if request.method == "POST":
        hour = int(request.form["hour"])

        data_filtered = df[df["Hour"] == hour]["Total"].tolist()
        if len(data_filtered) == 0:
            data_filtered = df["Total"].tolist()

        # Monte Carlo
        simulasi = [random.choice(data_filtered) for _ in range(10000)]

        prediksi = int(np.mean(simulasi))
        mean_val = round(np.mean(simulasi), 2)
        min_val = min(simulasi)
        max_val = max(simulasi)

        # Kategori otomatis
        if prediksi < 60:
            kategori = "Low"
        elif prediksi < 120:
            kategori = "Normal"
        elif prediksi < 180:
            kategori = "High"
        else:
            kategori = "Heavy"

        # Confidence
        confidence = round(100 - (np.std(simulasi) / mean_val) * 100, 2)

    return render_template(
        "index.html",
        prediksi=prediksi,
        mean_val=mean_val,
        min_val=min_val,
        max_val=max_val,
        kategori=kategori,
        confidence=confidence,
        simulasi=simulasi
    )


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port)

