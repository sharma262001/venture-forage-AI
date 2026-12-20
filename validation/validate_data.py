#!/usr/bin/env python3
"""
VentureForge AI - data validation.

Runs schema, range, consistency and distribution checks on
data/venture_forge_dataset_10k_FINAL.csv and writes:
  - docs/data/validation_results.json     (machine readable)
  - docs/data/data_quality_report.md      (human readable)

Usage (from the repo root):
    python validation/validate_data.py
    python validation/validate_data.py --data path/to/file.csv --strict

Exit code: 0 = no ERROR-level failures, 1 = at least one ERROR
(with --strict, WARN-level failures also return 1).

Severity:
    ERROR - data is structurally broken; do not train until fixed
    WARN  - suspicious / logically odd records; review, decide, document
    INFO  - observation that matters for modeling (not a defect)
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "data" / "venture_forge_dataset_10k_FINAL.csv"
OUT_DIR = ROOT / "docs" / "data"

REFERENCE_YEAR = 2026  # startup_age_years == REFERENCE_YEAR - founded_year
RUNWAY_CAP = 60.0

# --------------------------------------------------------------------------
# Expected schema
# --------------------------------------------------------------------------
EXPECTED_COLUMNS = [
    "startup_id", "startup_name", "industry", "sub_industry", "country", "city",
    "founded_year", "startup_age_years", "business_model", "target_customer",
    "team_size", "total_funding_usd", "annual_revenue_usd", "burn_rate_usd",
    "runway_months", "gross_margin_percentage", "total_funding_used_usd",
    "cash_on_hand_usd", "monthly_active_users", "customer_acquisition_cost_usd",
    "customer_lifetime_value_usd", "monthly_growth_rate", "customer_growth_rate",
    "retention_rate_percentage", "churn_rate_percentage", "market_size_usd",
    "market_growth_rate", "number_of_competitors", "competition_level",
    "uses_ai", "uses_ml", "uses_cloud", "uses_mobile", "uses_blockchain",
    "uses_api", "uses_iot", "uses_analytics", "funding_stage", "investor_count",
    "patent_count", "employee_growth_rate", "startup_status", "success_label",
]

INT_COLS = [
    "founded_year", "startup_age_years", "team_size", "monthly_active_users",
    "number_of_competitors", "uses_ai", "uses_ml", "uses_cloud", "uses_mobile",
    "uses_blockchain", "uses_api", "uses_iot", "uses_analytics", "investor_count",
    "patent_count", "success_label",
]
FLOAT_COLS = [
    "total_funding_usd", "annual_revenue_usd", "burn_rate_usd", "runway_months",
    "gross_margin_percentage", "total_funding_used_usd", "cash_on_hand_usd",
    "customer_acquisition_cost_usd", "customer_lifetime_value_usd",
    "monthly_growth_rate", "customer_growth_rate", "retention_rate_percentage",
    "churn_rate_percentage", "market_size_usd", "market_growth_rate",
    "employee_growth_rate",
]
BINARY_COLS = [c for c in EXPECTED_COLUMNS if c.startswith("uses_")] + ["success_label"]

CATEGORICAL_DOMAINS = {
    "industry": {"Technology", "SaaS", "FinTech", "HealthTech", "E-commerce",
                 "EdTech", "CleanTech", "AgriTech"},
    "business_model": {"B2B", "Subscription", "B2B2C", "Transaction-based", "B2C",
                       "Licensing", "Freemium", "Marketplace"},
    "target_customer": {"Consumers", "SMEs", "Enterprises", "Professionals",
                        "Financial Institutions", "Students", "Developers",
                        "Educational Institutions", "Healthcare Providers"},
    "competition_level": {"Low", "Medium", "High"},
    "funding_stage": {"Pre-Seed", "Seed", "Series A", "Series B", "Series C",
                      "Growth", "Late Stage", "Pre-IPO"},
    "startup_status": {"Active", "Bootstrapped", "Acquired", "Closed"},
}

# (min, max) inclusive; None = unbounded on that side
RANGES = {
    "founded_year": (2000, REFERENCE_YEAR),
    "startup_age_years": (0, 30),
    "team_size": (1, None),
    "total_funding_usd": (0, None),
    "annual_revenue_usd": (0, None),
    "burn_rate_usd": (0, None),
    "runway_months": (0, RUNWAY_CAP),
    "gross_margin_percentage": (0, 100),
    "total_funding_used_usd": (0, None),
    "cash_on_hand_usd": (0, None),
    "monthly_active_users": (0, None),
    "customer_acquisition_cost_usd": (0, None),
    "customer_lifetime_value_usd": (0, None),
    "monthly_growth_rate": (-100, 500),
    "customer_growth_rate": (-100, 500),
    "retention_rate_percentage": (0, 100),
    "churn_rate_percentage": (0, 100),
    "market_size_usd": (0, None),
    "market_growth_rate": (-100, 500),
    "number_of_competitors": (0, None),
    "investor_count": (0, None),
    "patent_count": (0, None),
    "employee_growth_rate": (-100, 1000),
}

STAGE_ORDER = ["Pre-Seed", "Seed", "Series A", "Series B", "Series C",
               "Growth", "Late Stage", "Pre-IPO"]


# --------------------------------------------------------------------------
# Result container
# --------------------------------------------------------------------------
class Check:
    def __init__(self, cid, group, severity, description, n_bad, n_total,
                 detail="", sample_ids=None):
        self.id = cid
        self.group = group
        self.severity = severity
        self.description = description
        self.n_bad = int(n_bad)
        self.n_total = int(n_total)
        self.detail = detail
        self.sample_ids = sample_ids or []

    @property
    def passed(self):
        return self.n_bad == 0

    def to_dict(self):
        return {
            "id": self.id, "group": self.group, "severity": self.severity,
            "description": self.description, "n_violations": self.n_bad,
            "n_checked": self.n_total,
            "pct_violations": round(100 * self.n_bad / max(self.n_total, 1), 3),
            "passed": self.passed, "detail": self.detail,
            "sample_startup_ids": self.sample_ids,
        }


class Validator:
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.checks: list[Check] = []
        self._n = 0

    def _add(self, group, severity, description, mask=None, n_bad=None,
             detail="", n_total=None):
        """mask = boolean Series where True means VIOLATION."""
        self._n += 1
        cid = f"{group[:3].upper()}-{self._n:03d}"
        samples = []
        if mask is not None:
            n_bad = int(mask.sum())
            if n_bad and "startup_id" in self.df.columns:
                samples = self.df.loc[mask, "startup_id"].head(5).tolist()
        self.checks.append(Check(cid, group, severity, description, n_bad or 0,
                                 n_total if n_total is not None else len(self.df),
                                 detail, samples))

    # ---------------------------------------------------------------- schema
    def schema(self):
        df, g = self.df, "Schema"
        missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
        extra = [c for c in df.columns if c not in EXPECTED_COLUMNS]
        self._add(g, "ERROR", "All 43 expected columns present, no extras",
                  n_bad=len(missing) + len(extra), n_total=len(EXPECTED_COLUMNS),
                  detail=f"missing={missing} extra={extra}" if (missing or extra) else "")
        self._add(g, "WARN", "Column order matches the documented schema",
                  n_bad=int(list(df.columns) != EXPECTED_COLUMNS), n_total=1)

        bad_types = []
        for c in INT_COLS:
            if c in df and not pd.api.types.is_integer_dtype(df[c]):
                bad_types.append(c)
        for c in FLOAT_COLS:
            if c in df and not pd.api.types.is_numeric_dtype(df[c]):
                bad_types.append(c)
        self._add(g, "ERROR", "Numeric columns have numeric dtypes",
                  n_bad=len(bad_types), n_total=len(INT_COLS) + len(FLOAT_COLS),
                  detail=str(bad_types) if bad_types else "")

        n_null = int(df.isna().sum().sum())
        cols = df.columns[df.isna().any()].tolist()
        self._add(g, "ERROR", "No missing values", n_bad=n_null,
                  n_total=df.size, detail=f"columns with nulls: {cols}" if cols else "")

        self._add(g, "ERROR", "startup_id is unique",
                  mask=df.startup_id.duplicated(keep=False))
        self._add(g, "ERROR", r"startup_id matches ^SU\d{6}$",
                  mask=~df.startup_id.astype(str).str.match(r"^SU\d{6}$"))
        self._add(g, "ERROR", "No fully duplicated rows", mask=df.duplicated(keep=False))

        str_cols = df.select_dtypes(include=["object", "string"]).columns
        ws = sum(int((df[c].astype(str) != df[c].astype(str).str.strip()).sum())
                 for c in str_cols)
        self._add(g, "WARN", "No leading/trailing whitespace in text columns",
                  n_bad=ws, n_total=len(df) * len(str_cols))

        for c in BINARY_COLS:
            self._add(g, "ERROR", f"{c} contains only 0/1", mask=~df[c].isin([0, 1]))

        for c, allowed in CATEGORICAL_DOMAINS.items():
            bad = ~df[c].isin(allowed)
            self._add(g, "ERROR", f"{c} values within the expected set", mask=bad,
                      detail=f"unexpected: {sorted(df.loc[bad, c].unique())[:10]}" if bad.any() else "")

        self._add(g, "INFO", "startup_name is unique (names are NOT unique; use startup_id as key)",
                  n_bad=int(df.startup_name.duplicated(keep=False).sum()),
                  detail=f"{df.startup_name.nunique()} distinct names across {len(df)} rows")

    # ---------------------------------------------------------------- ranges
    def ranges(self):
        df, g = self.df, "Range"
        for c, (lo, hi) in RANGES.items():
            bad = pd.Series(False, index=df.index)
            if lo is not None:
                bad |= df[c] < lo
            if hi is not None:
                bad |= df[c] > hi
            rng = f"[{'-inf' if lo is None else lo}, {'inf' if hi is None else hi}]"
            self._add(g, "ERROR", f"{c} within {rng}", mask=bad)

    # ----------------------------------------------------------- consistency
    def consistency(self):
        df, g = self.df, "Consistency"

        self._add(g, "ERROR", f"startup_age_years == {REFERENCE_YEAR} - founded_year",
                  mask=df.startup_age_years != (REFERENCE_YEAR - df.founded_year))

        expected_runway = (df.cash_on_hand_usd / df.burn_rate_usd).clip(upper=RUNWAY_CAP)
        self._add(g, "ERROR",
                  f"runway_months == min(cash_on_hand / burn_rate, {RUNWAY_CAP:.0f}) (±2%)",
                  mask=~np.isclose(df.runway_months, expected_runway, rtol=0.02, atol=0.05))

        self._add(g, "ERROR", "total_funding_used_usd <= total_funding_usd",
                  mask=df.total_funding_used_usd > df.total_funding_usd + 0.01)

        s = df.retention_rate_percentage + df.churn_rate_percentage
        self._add(g, "WARN", "retention + churn within 100 ± 15 (they are only approx. complements)",
                  mask=(s - 100).abs() > 15,
                  detail=f"sum range {s.min():.1f}-{s.max():.1f}; exact 100 in only "
                         f"{np.isclose(s, 100, atol=0.1).mean():.1%} of rows")

        m = df.groupby("sub_industry").industry.nunique() > 1
        self._add(g, "ERROR", "Each sub_industry maps to exactly one industry",
                  n_bad=int(m.sum()), n_total=df.sub_industry.nunique())
        m = df.groupby("city").country.nunique() > 1
        self._add(g, "ERROR", "Each city maps to exactly one country",
                  n_bad=int(m.sum()), n_total=df.city.nunique())

        boot = df.startup_status == "Bootstrapped"
        self._add(g, "ERROR", "Bootstrapped startups have no external funding or investors",
                  mask=boot & ((df.total_funding_usd > 0) | (df.investor_count > 0)))

        self._add(g, "WARN", "Zero funding but status is not 'Bootstrapped'",
                  mask=(df.total_funding_usd == 0) & ~boot)
        self._add(g, "WARN", "Funding > 0 but investor_count == 0",
                  mask=(df.total_funding_usd > 0) & (df.investor_count == 0))
        self._add(g, "WARN", "Revenue > 0 but monthly_active_users == 0",
                  mask=(df.annual_revenue_usd > 0) & (df.monthly_active_users == 0))
        self._add(g, "WARN", "Pre-IPO / Late Stage startups younger than 5 years",
                  mask=df.funding_stage.isin(["Pre-IPO", "Late Stage"]) & (df.startup_age_years < 5))
        self._add(g, "WARN", "customer_lifetime_value < customer_acquisition_cost (LTV/CAC < 1)",
                  mask=df.customer_lifetime_value_usd < df.customer_acquisition_cost_usd,
                  detail="Business-plausible (unprofitable unit economics) but a large share")
        self._add(g, "INFO", "uses_ml = 1 while uses_ai = 0",
                  mask=(df.uses_ml == 1) & (df.uses_ai == 0),
                  detail="ML is a subset of AI conceptually; flags are independent here")
        self._add(g, "WARN", "status = 'Closed' but success_label = 1",
                  mask=(df.startup_status == "Closed") & (df.success_label == 1),
                  detail="Label definition is not purely status-based - confirm with data owner")
        self._add(g, "INFO", "status = 'Acquired' but success_label = 0",
                  mask=(df.startup_status == "Acquired") & (df.success_label == 0))
        self._add(g, "INFO", "competition_level bands overlap on number_of_competitors",
                  n_bad=1 if (df.groupby("competition_level").number_of_competitors.agg(["min", "max"])
                              .sort_values("min").pipe(lambda t: (t["min"].iloc[1:].values <= t["max"].iloc[:-1].values).any())) else 0,
                  n_total=1,
                  detail="competition_level is not a clean threshold of number_of_competitors")
        stage_rank = df.funding_stage.map({s: i for i, s in enumerate(STAGE_ORDER)})
        med = df.groupby("funding_stage").total_funding_usd.median().reindex(STAGE_ORDER)
        self._add(g, "WARN", "Median funding increases monotonically with funding_stage",
                  n_bad=int((med.diff().dropna() < 0).sum()), n_total=len(STAGE_ORDER) - 1)

    # ---------------------------------------------------------- distribution
    def distributions(self):
        df, g = self.df, "Distribution"
        for c in ["total_funding_usd", "annual_revenue_usd", "monthly_active_users",
                  "burn_rate_usd", "cash_on_hand_usd", "team_size"]:
            q1, q3 = df[c].quantile([0.25, 0.75])
            iqr = q3 - q1
            out = (df[c] > q3 + 1.5 * iqr) | (df[c] < q1 - 1.5 * iqr)
            self._add(g, "INFO", f"{c}: IQR outliers (skew {df[c].skew():.1f}) - use log transform",
                      mask=out)

        p = df.success_label.mean()
        self._add(g, "INFO", "Class balance of success_label",
                  n_bad=0, detail=f"success rate {p:.1%} ({int(df.success_label.sum())} / {len(df)}) - mild imbalance")

        self._add(g, "INFO", "runway_months capped at 60 (censored values)",
                  mask=df.runway_months >= RUNWAY_CAP)

        num = df.select_dtypes("number").drop(columns=["success_label"])
        corr = num.corr().abs()
        pairs = [(a, b, round(corr.loc[a, b], 3))
                 for i, a in enumerate(corr.columns) for b in corr.columns[i + 1:]
                 if corr.loc[a, b] >= 0.9]
        self._add(g, "INFO", "Highly correlated feature pairs (|r| >= 0.9) - multicollinearity",
                  n_bad=len(pairs), n_total=len(corr.columns),
                  detail="; ".join(f"{a}~{b} ({r})" for a, b, r in pairs))

        for c in ["startup_status"]:
            r = df.groupby(c).success_label.mean().round(3).to_dict()
            self._add(g, "WARN",
                      f"LEAKAGE RISK: {c} is an outcome-type field strongly tied to success_label",
                      n_bad=1, n_total=1, detail=f"success rate by {c}: {r}")

    # ------------------------------------------------------------------ run
    def run(self):
        self.schema()
        self.ranges()
        self.consistency()
        self.distributions()
        return self.checks


# --------------------------------------------------------------------------
# Reporting
# --------------------------------------------------------------------------
def summarize(checks):
    out = {}
    for sev in ("ERROR", "WARN", "INFO"):
        sub = [c for c in checks if c.severity == sev]
        out[sev] = {"total": len(sub), "failed": sum(not c.passed for c in sub)}
    return out


def write_json(checks, df, path: Path, data_path: Path):
    payload = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "data_file": str(data_path.relative_to(ROOT)) if data_path.is_relative_to(ROOT) else str(data_path),
        "rows": len(df), "columns": df.shape[1],
        "summary": summarize(checks),
        "checks": [c.to_dict() for c in checks],
    }
    path.write_text(json.dumps(payload, indent=2))


def write_markdown(checks, df, path: Path, data_path: Path):
    s = summarize(checks)
    icon = {"ERROR": "🔴", "WARN": "🟠", "INFO": "🔵"}
    L = []
    L.append("# VentureForge AI - Data Quality Report\n")
    L.append(f"_Auto-generated by `validation/validate_data.py` on "
             f"{datetime.now():%Y-%m-%d %H:%M}._\n")
    L.append(f"- **File:** `{data_path.name}`")
    L.append(f"- **Shape:** {len(df):,} rows x {df.shape[1]} columns")
    L.append(f"- **Target:** `success_label` ({df.success_label.mean():.1%} positive)\n")
    L.append("## Summary\n")
    L.append("| Severity | Checks | Failed |")
    L.append("|---|---:|---:|")
    for sev in ("ERROR", "WARN", "INFO"):
        L.append(f"| {icon[sev]} {sev} | {s[sev]['total']} | {s[sev]['failed']} |")
    verdict = ("**PASS** - no structural errors; review the warnings below."
               if s["ERROR"]["failed"] == 0 else "**FAIL** - structural errors found.")
    L.append(f"\nOverall: {verdict}\n")

    for sev, title in (("ERROR", "Errors"), ("WARN", "Warnings (review & document)"),
                       ("INFO", "Modeling notes")):
        sub = [c for c in checks if c.severity == sev and not c.passed]
        L.append(f"## {icon[sev]} {title}\n")
        if not sub:
            L.append("_None._\n")
            continue
        L.append("| ID | Check | Rows | % | Detail |")
        L.append("|---|---|---:|---:|---|")
        for c in sub:
            d = c.detail.replace("|", "/")
            if c.n_total == 1:  # dataset-level flag, not a row count
                L.append(f"| {c.id} | {c.description} | - | - | {d} |")
            else:
                L.append(f"| {c.id} | {c.description} | {c.n_bad:,} | "
                         f"{100 * c.n_bad / max(c.n_total, 1):.2f}% | {d} |")
        L.append("")

    passed = [c for c in checks if c.passed]
    L.append(f"## ✅ Passed checks ({len(passed)})\n")
    by_group = {}
    for c in passed:
        by_group.setdefault(c.group, []).append(c.description)
    for grp, items in by_group.items():
        L.append(f"**{grp}** ({len(items)})")
        for it in items:
            L.append(f"- {it}")
        L.append("")
    path.write_text("\n".join(L))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, default=DEFAULT_DATA)
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    ap.add_argument("--strict", action="store_true",
                    help="exit 1 on WARN failures too")
    ap.add_argument("--no-report", action="store_true",
                    help="skip writing JSON/markdown files")
    args = ap.parse_args(argv)

    if not args.data.exists():
        print(f"ERROR: data file not found: {args.data}", file=sys.stderr)
        return 2
    df = pd.read_csv(args.data)
    checks = Validator(df).run()
    s = summarize(checks)

    print(f"Validated {len(df):,} rows x {df.shape[1]} cols  ({args.data.name})")
    for sev in ("ERROR", "WARN", "INFO"):
        print(f"  {sev:5s}: {s[sev]['failed']} of {s[sev]['total']} checks flagged")
    for c in checks:
        if not c.passed and c.severity in ("ERROR", "WARN"):
            print(f"  [{c.severity}] {c.id} {c.description} -> {c.n_bad:,} rows")

    if not args.no_report:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        write_json(checks, df, args.out_dir / "validation_results.json", args.data)
        write_markdown(checks, df, args.out_dir / "data_quality_report.md", args.data)
        print(f"Reports written to {args.out_dir}")

    if s["ERROR"]["failed"]:
        return 1
    if args.strict and s["WARN"]["failed"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
