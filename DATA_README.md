# Crunchbase-attributed company dataset

## Source and provenance

- Expected file: `data/raw/investments_VC.csv`
- Dataset attribution supplied by the project: Crunchbase `investments_VC.csv`.
- The checked-in project does not include the raw CSV, and its metadata does not independently
  prove provenance or grant redistribution rights. Obtain it from an authorized source and follow
  the applicable license/terms.
- The observed file has 49,438 rows and 39 columns. Its records and outcome history reach only
  through 2014; this is historical data, not a current startup directory.
- Raw files under `data/raw/` are excluded by `.gitignore` and must be obtained separately.

## Observed status distribution

| Source status | Rows | Modeling treatment |
|---|---:|---|
| operating | 41,829 | Excluded: eventual outcome is unknown |
| acquired | 3,692 | `success_label = 1` |
| closed | 2,603 | `success_label = 0` |
| missing | 1,314 | Excluded: outcome is unknown |

These are observed source-file counts. The loader logs the final acquired/closed counts after
filtering and rejects data that does not contain both classes.

## Cleaning

`ml.data_loader`:

1. Reads CSV with `encoding="latin1"` and strips whitespace around column names.
2. Normalizes status strings, labels acquired as 1 and closed as 0, and excludes operating and
   missing/unknown statuses.
3. Removes comma separators from funding amounts (including Indian grouping such as
   `17,50,000`); dashes and invalid values become missing numeric values.
4. Parses `founded_at`, `first_funding_at`, and `last_funding_at` with day-first date parsing and
   coercion for invalid dates.
5. Keeps missing founded-year values for fold-local median imputation and adds missingness flags
   for founding/funding timing and selected early funding amounts.
6. Extracts the first non-empty category from `category_list`.
7. Computes the elapsed months between founding and first funding when both dates are present.

## Target and feature handling

The target means historical acquisition versus recorded closure, not a general definition of
startup success. The main model uses a fixed feature allow-list: seed, angel, venture, grant,
convertible-note and equity-crowdfunding amounts; founded year and timing; missing indicators;
market, primary category, country, and state. Numeric imputation/scaling and category grouping/
one-hot encoding are fit inside the training pipeline, including each cross-validation fold.

The model does not use company identifiers, status, total funding, funding-round counts, last
funding date, later-round columns, or post-IPO amounts. A separate leakage demonstration uses
post-outcome funding fields but still excludes the target, status, and direct identifiers. This
baseline is not appropriate for deployment.

The source provides aggregate funding buckets rather than reliable dates for every funding event.
In particular, the `venture` amount may include investments made after an acquisition/closure
outcome date. Therefore the main model is **leakage-controlled by the requested feature allow-list,
but cannot be certified as strictly prospective** without event-level funding timestamps.

## Limitations and responsible use

- Historical coverage reaches only through 2014 and may not transfer to current markets.
- Survivorship and selection bias are likely; database coverage is not a census of all startups.
- Operating businesses are excluded, so the model only separates the two known status groups.
- Acquisition is not equivalent to profitability, product impact, or overall business quality.
- Location and industry may proxy for protected or socioeconomic factors. Audit subgroup performance
  and avoid consequential automated decisions.
- Scores and SHAP values are associations from this dataset/model, not causal explanations.
- Do not use the result as financial, legal, investment, or lending advice.
