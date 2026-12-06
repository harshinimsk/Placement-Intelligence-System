# Placement Intelligence System (Desktop GUI)

A professional-looking **Tkinter desktop application** for a college project:

- Load placement datasets (CSV)
- Preview dataset + show basic statistics
- Visual analytics (bar, pie, histogram, scatter, correlation heatmap)
- Train ML model (Random Forest / Logistic Regression)
- Predict placement outcome (Placed / Not Placed)
- Insights + feature importance

## Folder Structure

```
Placement_Intelligence_System_Desktop/
  app.py
  requirements.txt
  README.md
  tabs/
  utils/
```

## How to Run

1) Install dependencies

```bash
pip install -r requirements.txt
```

2) Run the application

```bash
python app.py
```

## Notes
- A target column like **Placed** / **Status** gives best results.
- You can choose target column in Prediction tab if auto-detection fails.
