# Inpatient Risk Screener

## Product Description

**inpatient-risk-screener** is a real-time risk screening tool for inpatient department physicians and medical insurance office staff. It uses a rule DSL engine to perform multi-dimensional risk scoring (hospitalization interval × diagnosis similarity × cost anomaly), calculates risk scores in real-time at admission submission, and provides attribution explanations to help physicians and medical insurance staff proactively identify suspected fragmented hospitalizations and other violations.

## Target Roles and Scenarios

- **Inpatient Department Physicians**: Triggered daily at admission submission; system calculates risk score and displays a popup warning for high-risk cases
- **Medical Insurance Office Staff**: Monitor high-risk patient list in real-time and verify upon receiving alerts

## Minimum Data Contract

| Field | Type | Description |
|-------|------|-------------|
| patient_id | string | Patient unique identifier |
| admission_date | string (YYYY-MM-DD) | Admission date |
| discharge_date | string (YYYY-MM-DD) | Discharge date |
| diagnosis_codes | string[] | Diagnosis ICD-10 code list |
| total_amount | float | Total hospitalization cost (CNY) |
| drg_code | string | DRG grouping code |

## Core Features

1. **Rule DSL Engine**: Supports hot-updatable JSON rule configuration; customizable hospitalization interval thresholds, diagnosis similarity weights, and cost anomaly thresholds
2. **Multi-dimensional Risk Scoring**: Hospitalization interval days × diagnosis similarity × cost anomaly; three-factor weighted fusion outputs a 0-1 risk score
3. **Attribution Explanation Generation**: Automatically generates narrative explanations such as "discharged 12 days ago, diagnosis similarity 0.8, cost deviation +25%"
4. **Multiple Output Forms**: CLI color terminal output, WeChat Work mock cards, CSV ledger, PDF report

## Installation

```bash
pip install -r requirements.txt
```

## Usage Examples

### Check Patient Risk

```bash
python cli.py check data/sample_patients.csv config/default_rules.json
```

### Single Patient Check

```bash
python cli.py check-single '{"patient_id":"P001","admission_date":"2026-05-20","discharge_date":"2026-05-10","diagnosis_codes":["J18.9"],"total_amount":8500.0,"drg_code":"Respiratory infection"}'
```

### Generate PDF Report

```bash
python cli.py report data/sample_patients.csv config/default_rules.json output.pdf
```

## Project Structure

```
inpatient-risk-screener/
├── src/
│   ├── models/          # Pydantic data models
│   ├── engine/         # Rule DSL and risk scoring engine
│   ├── adapters/        # CSV/JSON data adapters
│   └── output/          # CLI, CSV, PDF output
├── tests/               # Unit tests and E2E tests
├── data/                # Sample data
├── config/              # Default rule configuration
├── requirements.txt
└── README.md
```

## MVP Acceptance Story

Dr. Wang submits an admission application for "a patient." The system displays "Risk Score 0.85 (High)" with a warning: "This patient was discharged 12 days ago, suspected fragmented hospitalization." Dr. Wang verifies and decides to adjust the admission date, avoiding subsequent medical insurance rejection. The entire process takes < 10 seconds.

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
