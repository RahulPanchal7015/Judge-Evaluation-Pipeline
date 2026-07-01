# LLM-as-Judge Evaluation Pipeline

## Overview
This project implements an LLM-as-Judge pipeline that turns a structured test case into a structured verdict. It supports pointwise scoring, pairwise A/B comparison, bias checks, validation, audit logging, and report generation.

## Features
- Pointwise evaluation
- Pairwise A/B comparison
- Structured JSON verdicts
- Explicit rubric
- Bias mitigation
- Position-bias checks
- Length-bias checks
- Judge validation
- Audit logging
- JSON and CSV reports

## Architecture
1. Load YAML / JSON test suite
2. Build judging prompt from rubric
3. Call judge model
4. Parse structured verdict with fallback for malformed JSON
5. Run bias checks
6. Aggregate per-case results
7. Emit suite report

## Setup
```bash
git clone <your-repo-url>
cd judge_pipeline
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Environment Variables
- `GROQ_API_KEY`
- `JUDGE_MODEL`
- `JUDGE_PROVIDER`
- `LOG_FILE`

## Run Pointwise Suite
```bash
python run_suite.py evals/sample_suite.yaml
```

## Run Pairwise Comparison
```bash
python run_suite.py evals/sample_suite.yaml evals/sample_suite_v2.yaml
```

## Rubric
- Correctness
- Faithfulness
- Completeness
- Instruction-following
- Tone / safety

## Bias Handling
- Position bias: run both A/B orders and report flip rate
- Verbosity bias: padded-answer probe
- Self-enhancement: use a different model family for the judge
- Sycophancy: grounded per-criterion scoring
- Score clustering: calibrate or switch to pairwise

## Validation
- Agreement with human / gold labels
- Cohen’s kappa or correlation
- Test-retest consistency
- Adversarial probes

## Reports
Generated files:
- `reports/pointwise_report.json`
- `reports/pointwise_report.csv`
- `reports/pairwise_report.json`
- `reports/pairwise_report.csv`
- `logs/judge_audit.jsonl`

## Author
Rahul Panchal
