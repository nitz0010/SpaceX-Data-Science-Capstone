# 🚀 SpaceX Falcon 9 First-Stage Landing Prediction

Capstone project for the **IBM Data Science Professional Certificate**. It predicts whether the first stage of a SpaceX Falcon 9 rocket will land successfully, using launch data, exploratory analysis, an interactive map and dashboard, and machine-learning classifiers.

**Why it matters:** SpaceX advertises Falcon 9 launches at about **$62M**, versus **$165M+** for providers that can't reuse their boosters. The savings come from reusing the first stage, so predicting a successful landing helps estimate the cost of a launch.

---

## Contents

- [Project structure](#project-structure)
- [Getting started](#getting-started)
- [Data](#data)
- [Methodology](#methodology)
- [Dashboard](#dashboard)
- [Results](#results)
- [Visuals](#visuals)
- [Limitations](#limitations)
- [Acknowledgements](#acknowledgements)

## Project structure

| Step | File | Description |
|------|------|-------------|
| 1 | [`01_data_collection.ipynb`](01_data_collection.ipynb) | Downloads all past Falcon 9 launches from the SpaceX API into one tidy table (`data/spacex_launches.csv`). *Optional.* |
| 2 | [`02_eda_visualization.ipynb`](02_eda_visualization.ipynb) | Exploratory analysis with Seaborn and Matplotlib: success by site, orbit, payload, flight number and year. |
| 3 | [`03_interactive_map_folium.ipynb`](03_interactive_map_folium.ipynb) | Folium map of launch sites with outcome markers and a distance helper. |
| 4 | [`04_ml_prediction.ipynb`](04_ml_prediction.ipynb) | Logistic Regression, SVM, Decision Tree and KNN, tuned with grid search and compared with a baseline. |
| – | [`spacex_dash_app.py`](spacex_dash_app.py) | Interactive Plotly Dash dashboard. |
| – | [`spacex_data.py`](spacex_data.py) | Shared data loader used by every notebook and the dashboard. |

```
.
├── 01_data_collection.ipynb
├── 02_eda_visualization.ipynb
├── 03_interactive_map_folium.ipynb
├── 04_ml_prediction.ipynb
├── spacex_dash_app.py
├── spacex_data.py
├── requirements.txt
├── data/        # generated dataset (git-ignored)
├── images/      # figures and the exported map, written by the notebooks
└── results/     # model_metrics.csv, written by notebook 04
```

## Getting started

**Requirements:** Python 3.10 or newer.

```bash
git clone <your-repo-url>
cd <your-repo-folder>

python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

Run the notebooks from the repository root, in order (02 → 03 → 04, with 01 first if you want fresh API data):

```bash
jupyter lab
```

Launch the dashboard:

```bash
python spacex_dash_app.py
```

Then open <http://127.0.0.1:8050>.

> **Windows tip:** if activating the environment is blocked by an execution-policy error, skip activation and call the environment's Python directly, for example `.venv\Scripts\python spacex_dash_app.py`.

## Data

The project reads its data through `spacex_data.py`, which picks a source in this order:

1. `data/spacex_launches.csv`, created by notebook 01 from the community [SpaceX API](https://github.com/r-spacex/SpaceX-API). This gives the most recent launches.
2. IBM's hosted reference dataset (`dataset_part_2.csv`), used as a fallback. Because of this, the project works out of the box even if the API is unavailable.

Each notebook prints a `Source:` line showing which dataset it used.

- **Unit of analysis:** one Falcon 9 launch.
- **Target (`Class`):** `1` if the first stage landed successfully, `0` otherwise. Launches with no landing attempt count as `0`, following the course convention.
- **Features:** flight number, payload mass (kg), orbit, launch site, landing pad, booster block and serial, number of previous flights and reuses, grid fins, landing legs.

## Methodology

1. **Collect:** query the API and resolve launch-pad, payload, core and landing-pad IDs into readable values.
2. **Explore:** compare landing success across launch sites, orbits, payload mass and time.
3. **Map:** place launches geographically and inspect each site's surroundings.
4. **Model:** each model is one scikit-learn `Pipeline` (impute, then scale numeric features and one-hot encode categorical ones, then classify). Hyperparameters are tuned with 5-fold stratified grid search on the training set. The final score comes from a stratified 20 % hold-out test set. A majority-class baseline shows what accuracy is possible without learning anything.

## Dashboard

Built with Plotly Dash:

- **Launch-site dropdown:** all sites, or a single one.
- **Payload slider:** limits both charts to launches within a mass range.
- **Pie chart:** successful landings per site, or landed vs. not landed for one site.
- **Scatter plot:** payload mass against landing result, coloured by orbit.

## Results

Test-set scores from notebook 04. The full table is saved to [`results/model_metrics.csv`](results/model_metrics.csv).

<!-- Fill this table from results/model_metrics.csv after running notebook 04. -->

| Model | CV accuracy | Test accuracy | Test F1 |
|-------|-------------|---------------|---------|
| Baseline (majority class) | – | – | – |
| Logistic Regression | – | – | – |
| SVM | – | – | – |
| Decision Tree | – | – | – |
| KNN | – | – | – |

**Takeaways:** *(add two or three sentences here: which model did best, which features seemed to matter, and how it compares with the baseline)*

## Visuals

Figures are generated by the notebooks and saved to [`images/`](images/).

| Success rate by launch site | Success rate by year |
|:---:|:---:|
| ![Success by launch site](images/success_by_launch_site.png) | ![Success by year](images/success_by_year.png) |

| Model comparison | Confusion matrices |
|:---:|:---:|
| ![Model comparison](images/model_comparison.png) | ![Confusion matrices](images/confusion_matrices.png) |

The interactive launch-site map is exported to `images/launch_sites_map.html`. GitHub doesn't render Folium maps inline, so open that file locally or host it with GitHub Pages.

## Limitations

- The dataset is small, so the test set holds only a few dozen launches. Test accuracy is a noisy estimate, and small gaps between models aren't meaningful.
- Launches with no landing attempt are labelled `0`, which mixes "didn't try" with "tried and failed". Notebook 01 prints the success rate for attempted landings only.
- `Block`, `ReusedCount` and `Serial` come from the API's per-core records and describe the booster today, not at the time of each launch.
- The SpaceX API is community-maintained, and its fields and availability can change.

## Acknowledgements

Built as part of the IBM Data Science Professional Certificate capstone. Launch data comes from the community-maintained SpaceX API and IBM's course dataset.
