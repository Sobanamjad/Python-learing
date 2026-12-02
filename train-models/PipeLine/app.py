import pickle
import numpy as np
import pandas as pd
from flask import Flask, request, render_template_string

app = Flask(__name__)

pipeline = pickle.load(open('pipeline.pkl', 'rb'))

# Dataset se unique values lo — dropdown options ke liye
DATA_PATH = '../../Scikit-learn/datasets/pipe-dataset.csv'
df = pd.read_csv(DATA_PATH)

FEATURES = [c for c in df.columns if c not in ("Time", "Accident_severity")]
# hours_of_day dataset mein nahi — Time se derive hota tha, isliye alag se add karte hain
FEATURES.append("hours_of_day")

NUMERIC_COLS = {"Number_of_vehicles_involved", "Number_of_casualties", "hours_of_day"}

# Har column ke unique values (categorical ke liye)
OPTIONS = {}
for col in FEATURES:
    if col in NUMERIC_COLS:
        continue
    vals = sorted(df[col].dropna().unique().tolist())
    OPTIONS[col] = [str(v) for v in vals]

LABELS = {0: "Fatal Injury", 1: "Serious Injury", 2: "Slight Injury"}

HTML = """<!doctype html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Accident Severity Predictor</title>
<style>
  * { box-sizing: border-box; font-family: 'Segoe UI', Arial, sans-serif; margin: 0; }
  body {
    background: #0d1117; color: #e6edf3;
    font-family: 'Segoe UI', Arial, sans-serif;
    padding: 30px 16px;
  }
  .wrap { max-width: 1100px; margin: 0 auto; }
  h1 {
    font-size: 28px; text-align: center;
    background: linear-gradient(90deg,#f97316,#eab308,#22c55e);
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  p.sub { text-align: center; color: #8b949e; margin: 6px 0 26px; }
  .grid {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 14px;
  }
  .field label { display: block; font-size: 12px; color: #8b949e; margin-bottom: 4px; }
  select, input[type=number] {
    width: 100%; padding: 9px 10px; font-size: 14px;
    background: #161b22; color: #e6edf3;
    border: 1px solid #30363d; border-radius: 8px; outline: none;
  }
  select:focus, input:focus { border-color: #f97316; }
  button {
    display: block; margin: 26px auto 0; padding: 14px 60px;
    font-size: 16px; font-weight: 700; color: #fff; border: none;
    border-radius: 10px; cursor: pointer;
    background: linear-gradient(135deg,#f97316,#dc2626);
  }
  button:hover { opacity: .9; }
  .result {
    margin-top: 26px; padding: 22px; border-radius: 12px;
    background: #161b22; border: 1px solid #30363d; text-align: center;
  }
  .result .label { font-size: 12px; letter-spacing: .1em; color: #8b949e; text-transform: uppercase; }
  .result .value { font-size: 30px; font-weight: 800; margin-top: 6px; }
  .sev-0 { color: #ef4444; }
  .sev-1 { color: #f59e0b; }
  .sev-2 { color: #22c55e; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Accident Severity Predictor</h1>
  <p class="sub">Random Forest + Pipeline (31 features)</p>

  <form method="post">
    <div class="grid">
      {% for f in fields %}
      <div class="field">
        <label>{{ f }}</label>
        {% if f in numeric %}
          <input type="number" name="{{ f }}" step="1" min="0" required>
        {% else %}
          <select name="{{ f }}" required>
            <option value="">-- select --</option>
            {% for o in options[f] %}<option value="{{ o }}">{{ o }}</option>{% endfor %}
          </select>
        {% endif %}
      </div>
      {% endfor %}
    </div>
    <button type="submit">Predict Severity</button>
  </form>

  {% if result is not none %}
  <div class="result">
    <div class="label">Predicted Accident Severity</div>
    <div class="value sev-{{ result }}">{{ label }} ({{ result }})</div>
  </div>
  {% endif %}
</div>
</body>
</html>"""


@app.route('/', methods=['GET', 'POST'])
def index():
    result = label = None
    if request.method == 'POST':
        row = []
        for col in FEATURES:
            val = request.form[col]
            if col in NUMERIC_COLS:
                row.append(int(float(val)))
            else:
                row.append(val)
        X = np.array([row])
        pred = int(pipeline.predict(X)[0])
        result = pred
        label = LABELS.get(pred, f"Class {pred}")
    return render_template_string(
        HTML,
        fields=FEATURES,
        options=OPTIONS,
        numeric=NUMERIC_COLS,
        result=result,
        label=label,
    )


if __name__ == '__main__':
    app.run(debug=True)
