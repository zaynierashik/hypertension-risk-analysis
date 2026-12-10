# Hypertension Risk Analysis

This project explores a dataset of patient demographic, lifestyle, and clinical measurements alongside their recorded hypertension labels. It includes notebooks for inspecting and preparing the source dataset, and a Streamlit dashboard for exploring the records. The analysis is descriptive and does not diagnose or predict individual hypertension risk.

## Data inspection and preprocessing

The inspection notebook, `notebooks/data_inspection.ipynb`, examines the dataset structure, summary statistics, missing values, duplicates, possible outliers, and relationships between recorded hypertension labels and demographic, lifestyle, and clinical measurements.

The preprocessing notebook, `notebooks/data_preprocessing.ipynb`, prepares `data/raw/hypertension_dataset.csv` for analysis. It standardises categorical text, labels missing categorical responses as `Unknown`, and retains missing numerical measurements rather than filling them with estimates. It also adds pulse pressure, calculated from systolic and diastolic blood pressure, while preserving the original measurements. The cleaned dataset is saved to `data/processed/preprocessed_data.csv`.

## Run the notebooks

1. From the project root, create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install the project dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Open the notebooks in VS Code with the Jupyter extension, and select the project's `.venv` Python environment as the notebook kernel.
4. Set the notebooks' working directory to the `notebooks/` folder. Run `data_inspection.ipynb`, then run `data_preprocessing.ipynb`.

## Run the Streamlit app

After preprocessing has created `data/processed/preprocessed_data.csv`, run this from the project root:

```bash
streamlit run app.py
```

The dashboard includes a data overview and an interactive visualisation section. Use its filters to explore age, gender, smoking status, physical activity, and family history, then compare hypertension labels across categories and numerical measurements.