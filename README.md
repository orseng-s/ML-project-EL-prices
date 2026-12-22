# Predicting electricity prices in NO2 using machine learning

**Applied machine learning project | Sjur Hedberg Ørseng | 2026**

Can historical electricity prices, weather observations and power system data explain and help predict hourly electricity prices in southern Norway?

This project investigates the Norwegian electricity bidding zone NO2 using more than 40,000 hourly observations from January 2022 to August 2026. It compares three regression algorithms against simple historical-price baselines.

**Key finding:** Adding the price from 24 hours earlier substantially improved all three models. Linear regression performed best on the test period, outperforming both tree-based models and the previous-day baseline. The improvement over that baseline was modest in MAE, but more pronounced in RMSE.

[Read the full project report (PDF)](Exam%20Project%20Report%20final.pdf)

## Results

The final models were evaluated on a chronological 80/20 train/test split, with 32,542 training observations and 8,136 test observations after creating the 24-hour lag.

| Model | MAE (NOK/kWh) | R² |
|---|---:|---:|
| **Linear regression** | **0.188** | **0.547** |
| Previous-day price | 0.191 | 0.427 |
| Gradient boosting | 0.225 | 0.313 |
| Random forest | 0.240 | 0.240 |
| Previous-week price | 0.259 | 0.104 |
| Training-set mean | 0.310 | -0.030 |

*Results rounded from the original project report. The tree-based models shown use their initial configurations with the 24-hour lag included. Small numerical differences may occur when rerunning the code with a different software environment.*

The linear model achieved an RMSE of approximately **0.272 NOK/kWh**. Before adding the historical price feature, its MAE was 0.513 NOK/kWh. All three initial models performed worse than the simple mean baseline. This illustrates why selecting informative features and establishing meaningful baselines mattered more than increasing model complexity in this experiment.

## Data and methodology

The master dataset contains 40,702 consecutive hourly observations from 1 January 2022 to 23 August 2026 (UTC), with 16 columns before the lag features are added.

| Data | Source |
|---|---|
| Hourly NO2 electricity prices (NOK/kWh) | [Hva koster strømmen?](https://www.hvakosterstrommen.no/strompris-api) |
| Temperature, wind speed and precipitation | [MET Norway Frost API](https://frost.met.no/) |
| Physical electricity flows | [Statnett](https://www.statnett.no/) |
| Weekly reservoir filling levels | [NVE](https://api.nve.no/doc/magasinstatistikk) |

The workflow includes:

- Collecting and combining data from multiple sources with different time resolutions.
- Harmonising timestamps and handling daylight-saving time and ISO calendar weeks.
- Aggregating weather observations from four stations across NO2.
- Exploring seasonal, hourly and weather-related price patterns.
- Engineering calendar features and a 24-hour historical-price feature.
- Comparing linear regression, random forest and gradient boosting with the training-mean, previous-day and previous-week baselines.
- Evaluating with MAE, RMSE and R², using a chronological split rather than random shuffling.

The 2022 energy crisis is retained in the final dataset. Excluding 2022 was explored separately, but would also change the chronological split and make direct comparison more difficult.

## Repository guide

| File | Purpose |
|---|---|
| `exploratory_analysis.py` | Descriptive statistics and exploratory visualisations |
| `train_models.py` | Model training, baselines, evaluation and prediction plots |
| `fetch_market_data.py` | Fetches electricity prices and reservoir statistics; prepares physical-flow data |
| `met_data.py` | Retrieves and aggregates weather observations |
| `merge.py` | Combines intermediate datasets |
| `test_met.py` | Queries weather-station metadata |
| `weather_data_analysis.py` | Supporting weather-data exploration |
| `master_data.csv` | Prepared modelling dataset (required to reproduce the results) |
| `requirements.txt` | Python dependencies |

The collection and merge scripts document the original data preparation process; they are not yet a fully automated, end-to-end data pipeline. Some intermediate files must be prepared before those scripts can be rerun.

## Running the analysis

Python 3.12 is recommended. From the repository root, install the dependencies in a virtual environment:

```bash
python -m venv .venv
```

Activate the environment:

- Windows PowerShell: `.\.venv\Scripts\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

Then install dependencies:

```bash
python -m pip install -r requirements.txt
```

Place the prepared `master_data.csv` in the repository root. If it is not distributed with the repository, it must be obtained or rebuilt from the cited sources under their applicable terms.

```bash
python exploratory_analysis.py
python train_models.py
```

These scripts print descriptive statistics or model evaluation metrics and display plots. No API credentials or live data requests are needed when using the prepared dataset.

### Optional: Frost API setup

For the weather collection and station lookup scripts, register for your own Frost API credentials. Create a local `.env` file in the repository root:

```dotenv
FROST_CLIENT_ID=your_client_id
FROST_CLIENT_SECRET=your_client_secret
```

Keep this file private. Never commit API credentials to Git.

## Limitations and next steps

This is a **retrospective modelling study, not an operational day-ahead forecasting system**. Observed weather and physical electricity flows for the target hour may not be known when a real forecast must be issued. Historical price availability also depends on the forecast horizon and market clearing time.

The test period was used for exploratory hyperparameter comparisons, so the results should not be interpreted as a fully independent estimate of future performance. A stronger next iteration would:

1. Define a precise forecasting horizon and restrict inputs to information available at the forecast cutoff.
2. Use rolling or expanding-window validation for model selection, keeping a final test period untouched.
3. Compare additional market drivers, cyclic calendar encodings and forecast uncertainty against the historical-price baselines.

The original report includes the exploratory analysis, modelling experiments, discussion and references. All data remain subject to the respective providers' terms; source attribution does not by itself grant redistribution rights.
