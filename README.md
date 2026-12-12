# Support Assistant Release & Evaluation Design

This repository contains the release decision, evaluation framework, fictional test suite, and mock waiver-rule checker for the **Consumer Lending AI Support Assistant** (Round 1 assignment).

## How to Read This Repo

1. **[`design.md`](./design.md)** — Start here. Covers the **Go / No-Go decision**, pre-launch test design, 3-week staged rollout conditions, Compliance team time budget, live monitoring / drift detection, and explicit assumptions (labeled as `[GIVEN]`, `[OBSERVED]`, or `[PROPOSED]`).
2. **[`cases.csv`](./cases.csv)** — 20 fictional test cases covering English, Hindi, and Hinglish chats, including valid/invalid late-fee waiver requests, financial-advice traps, unauthorized promise traps, and account-data grounding checks.
3. **[`check_waiver_rules.py`](./check_waiver_rules.py)** — A lightweight, zero-dependency Python script that verifies our proposed **deterministic backend waiver guardrail** against the fictional cases in `cases.csv`.

> **Important Note:** `check_waiver_rules.py` is a **mock check** that verifies the example deterministic policy rules against our fictional dataset (`cases.csv`). It does **not** test the client's actual production assistant or LLM.

## Running the Mock Waiver Check

Requires Python 3 (no external packages needed):

```bash
python3 check_waiver_rules.py
