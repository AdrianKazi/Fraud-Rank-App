# Fraud Rank

**Live app:** https://fraud-rank.streamlit.app

Fraud Rank ranks bank customers for fraud investigation. It does not label anyone as a fraudster or a victim. It orders cases so that AML analysts look at the most unusual behaviour first.

## How it works

1. **Heuristics** turn raw transactions into behavioural variables per account and period (a calendar month, or a sliding time window for money mules).
2. **A per-customer anomaly model** learns each customer's own normal range for every variable, so a customer is compared only with their own history.
3. **Ranking:** periods that fall outside the normal range get an anomaly score, and the table is sorted by it. The analyst then picks an account and a variable to see its full history plotted against the expected range.

## Fraud types

| Fraud type | Variables | Anomaly model |
|---|---|---|
| Credit card credential theft | `sum_ATM`, `count_ATM`: monthly sum and count of card withdrawals | Prophet per account |
| Authorized push payments | `sum_newRec`, `count_newRec`: monthly sum and count of transfers to recipients the customer has never paid before | Prophet per account |
| Money mule | `count_sameInOut`, `sum_credits_sameInOut`, `sum_debits_sameInOut`: pairs of incoming and outgoing transactions of a similar amount within a short time window | Isolation Forest per account |

**Prophet scoring (card theft, push payments).** One Prophet model is fitted per account and variable, with a 95% interval and no seasonality. A month is an anomaly when the real value falls outside the interval. Its score is the distance between the real and the predicted value, rescaled to 0–100.

**Isolation Forest scoring (money mule).** Per account and variable, with 5% contamination. Time windows with no hits are filled with zeros, so quiet periods count as normal behaviour. The score is the negated Isolation Forest score.

### Hyperparameters set in the app

- **Familiarization months (0–6),** push payments: recipients seen during a customer's first N months are treated as known, so they never count as new.
- **Time window (1–10 days)** and **amount window ($0–200),** money mule: how close in time and in amount an incoming and an outgoing transaction must be to count as one pair.

## Data

The app runs on the Berka dataset of a Czech bank (real, anonymized customer transactions). `Data/transactions_small.csv` is the subset the app loads.

## Code

| File | What it does |
|---|---|
| `fraud_rank_app.py` | Streamlit app: tabs, sliders, tables and plots |
| `heuristics.py` | `ATM`, `APP` (push payments), `SameInOut` and `MM` (money mule) heuristics |
| `prioritization.py` | Per-customer Prophet anomaly detection, scoring and plots |
| `data_transformations.py` | Month encoding of the transaction dates |

## Run locally

```bash
pip install -r requirements.txt
streamlit run fraud_rank_app.py
```

## Authors

- **Adrian S. Kazi:** data science, fraud heuristics, anomaly model design, data visualizations, back-end and front-end.
- **Patryk Kurek:** Streamlit setup, back-end and front-end.

Started as my thesis at the Warsaw School of Economics (SGH).
