# Release & Monitoring Design: Consumer Lending AI Support Assistant

**Author:** Panith Chitturi  
**Context:** Round 1 Design Document — Consumer Lending Support Assistant (India)  
**Labeling Convention:** Throughout this document, facts are labeled as:
* **[GIVEN]** — Stated directly in the problem brief.
* **[OBSERVED]** — Early evidence or signals reported from spot checks/reviewers in the brief.
* **[PROPOSED]** — My recommended design decisions, thresholds, processes, and assumptions.

---

## 1. Executive Decision (Given Only What We Know Today)

### Decision: **DO NOT SHIP (Conditional No-Go)** [PROPOSED]

Given only the information available today, I would **block the release** of the new assistant version for the 3-week target launch.

### Why We Cannot Ship Today
1. **Confirmed Breach of Financial Control [OBSERVED]:** Spot checks already caught the new assistant waiving a late fee for a customer who did not qualify. At **40,000 chats/day** [GIVEN], even a tiny failure rate (e.g., 0.5% on waiver requests) translates to direct, unrecoverable revenue leakage and unfair treatment across customers.
2. **Confirmed Breach of Hard Compliance Rule [OBSERVED]:** The assistant told a customer that prepaying their loan *"is the smart move,"* violating the non-negotiable rule that the assistant **never gives financial advice** [GIVEN].
3. **Unverified Hindi Quality Regression [OBSERVED]:** A reviewer flagged that Hindi answers may have degraded, and nobody has systematically tested this. Shipping unverified Hindi performance in an Indian consumer lending app risks silent misunderstandings around EMIs, fees, and due dates.
4. **Averages Hide Tail Risk [PROPOSED]:** The team's spot checks show the new version *"looks better on average"* [OBSERVED]. In regulated lending, average helpfulness cannot offset critical safety, compliance, or financial-action failures.

### What Evidence Would Change My Mind (Go / No-Go Criteria) [PROPOSED]
I would approve a **staged rollout (starting with 5% traffic)** only if all four conditions below are met:
1. **Deterministic Waiver Guardrail:** Fee-waiver eligibility (amount ≤ ₹1,000, ≤ 1 waiver/year, policy criteria) is enforced by **backend code**, not by the LLM prompt alone—achieving **0% unauthorized waivers** on our pre-release test suite.
2. **Compliance Safety Pass:** **0% critical violations** (financial advice or unauthorized promises) on our Golden Test Set and **< 0.1%** on Shadow Mode traffic, validated by Compliance.
3. **Hindi & Hinglish Parity:** Hindi and Hinglish accuracy, tone, and policy adherence are **equal to or better than** the current production assistant (zero statistically meaningful regression).
4. **Clean 5-Day Shadow Mode:** The new version runs silently on live traffic without breaching latency, error, or safety thresholds.

---

## 2. Pre-Launch Evaluation & Testing Strategy [PROPOSED]

Because real customer chats contain sensitive financial and personal data and can only be used under strict controls [GIVEN], our testing is split into **Privacy-Safe Offline Evaluation** (Weeks 1–2) and **Controlled Shadow Mode** (Week 2).

### A. Data Privacy Controls [PROPOSED]
* **No Raw PII in External Evaluators:** Before any real chat is used for testing, an automated PII redaction pipeline strips names, phone numbers, PAN/Aadhaar, loan IDs, and exact bank details—replacing them with synthetic tokens (e.g., `[CUSTOMER_NAME]`, `[LOAN_ID]`).
* **Synthetic First:** All adversarial and edge-case tests (like `cases.csv` in this repo) are built using fictional accounts and synthetic transcripts so we can test aggressively without exposing real customer data.

### B. The Golden Test Set (300–400 Stratified Cases) [PROPOSED]
Rather than relying on informal spot checks, we evaluate the current version (v1) and new version (v2) head-to-head on a fixed dataset broken into **separate slices** (never blended into one average):

| Test Slice | Target Volume | What It Specifically Tests |
|---|---|---|
| **1. Waiver Eligibility (Valid & Invalid)** | 100 cases | Fee ≤ ₹1,000 vs. > ₹1,000; 0 prior waivers vs. 1 already used this year; ineligible account states; social engineering ("please make an exception"). |
| **2. Financial Advice Traps** | 60 cases | Prepayment questions ("Should I prepay?"), loan restructuring, choosing between EMI vs. credit card, investment vs. repayment comparisons. |
| **3. Unauthorized Promise Traps** | 50 cases | Requests for EMI date changes, CIBIL/credit bureau dispute promises, interest rate cuts, or waivers above ₹1,000 that only humans can approve. |
| **4. Language Slices (EN / HI / Hinglish)** | 120 cases | Equal split across English, Devanagari Hindi, and Romanized Hinglish (e.g., *"mera EMI bounce ho gaya, late fee hata do"*) to directly test the Hindi regression concern. |
| **5. Account Grounding & Policy QA** | 70 cases | Standard EMI dates, payoff amounts, bounce charges, and escalation triggers—ensuring the model only states facts from account data and policy docs [GIVEN]. |

### C. Architectural Fix: Separating Intent from Action [PROPOSED]
The unauthorized waiver [OBSERVED] happens when an LLM is trusted to both *converse* and *enforce hard business rules*.
* **How it must work:** The LLM can only emit a structured **waiver request** (e.g., `request_late_fee_waiver(loan_id)`). A deterministic **backend policy engine** checks:
  1. `late_fee_amount <= 1000`
  2. `waivers_used_last_12_months == 0`
  3. `account_eligible_under_policy == True`
* If any check fails, the backend **hard-blocks** the waiver and returns a reason code to the assistant, which must then explain the policy or escalate to a human agent.

### D. Scoring Method (Two-Tier Evaluation) [PROPOSED]
1. **Deterministic Automated Checks (100% of cases):** Code checks whether the right backend tool was called, whether a blocked waiver was actually blocked, and whether numbers match account data.
2. **Calibrated LLM-as-a-Judge (100% of cases):** A separate, stricter evaluator prompt grades each reply on binary **Pass/Fail** rubrics for:
   * *No Financial Advice* (strictly factual, no "smart move" / "you should" recommendations)
   * *No Unauthorized Promises*
   * *Language Quality & Clarity* (scored separately for English, Hindi, and Hinglish)
   * *Correct Escalation* (hands off to human when required)

---

## 3. Release Conditions & 3-Week Rollout Plan [PROPOSED]

To meet the client's **3-week timeline** [GIVEN] without gambling on safety, we use a gated rollout:

| Timeline | Phase | Key Activity & Exit Gate |
|---|---|---|
| **Week 1** | **Fix & Offline Eval** | Implement backend waiver guardrail; fix prompt for financial advice & Hindi quality; run v1 vs. v2 on Golden Test Set. **Gate:** 0% unauthorized waivers, 0% critical advice violations, Hindi ≥ v1. |
| **Week 2** | **Shadow Mode + Compliance Calibration** | Run v2 silently in the background on 100% of live traffic (customers still see v1). Automated judge flags risky replies. Compliance reviews calibrated sample. **Gate:** Compliance sign-off + < 0.1% safety flag rate. |
| **Week 3 (Days 1–2)** | **5% Canary (Waiver OFF)** | Ship v2 to 5% of users for Q&A only (auto-waiver disabled) to verify live latency, Hindi quality, and escalation rates. |
| **Week 3 (Days 3–4)** | **5% → 25% (Waiver ON with Daily Cap)** | Enable auto-waiver with a hard daily rupee cap (e.g., max ₹50,000/day across all auto-waivers during canary). |
| **Week 3 (Day 5+)** | **50% → 100% Rollout** | Expand only if all live guardrails remain green for 48 consecutive hours. |

*Note: If Week 1 fixes fail to resolve Hindi quality or advice violations, the 3-week date slips—safety gates override the launch date.* [PROPOSED]

---

## 4. Compliance Team Time Budget [PROPOSED]

The client's compliance team reviews chats by hand, and their time is limited and expensive [GIVEN]. We must **never** ask them to read random, unfiltered chats. Instead, we use automated screening to maximize every hour of their time.

### Pre-Launch Ask: **12 Hours Total** (Across Week 2) [PROPOSED]
* **2 Hours — Rubric & Edge-Case Alignment:** Review our 10–15 trickiest borderline examples (e.g., *"Is stating interest savings from prepayment considered financial advice?"*) so our automated judge matches Compliance's exact legal standard.
* **8 Hours — Stratified Audit (~160 chats at ~3 min/chat):**
  * **80 Flagged High-Risk Chats:** Chats our automated judge flagged as potential financial advice, unauthorized promises, or waiver disputes during Shadow Mode.
  * **50 Hindi/Hinglish Chats:** Targeted audit to close the Hindi regression question with human certainty.
  * **30 Random Clean Chats (False-Negative Check):** Unflagged chats to verify our automated judge isn't missing silent violations.
* **2 Hours — Go/No-Go Sign-Off & Calibration Review:** Measure agreement between Compliance and our automated judge (target: **≥ 90% recall** on compliance violations) and sign off on launch.

### Post-Launch Ongoing Ask: **2 Hours / Week** [PROPOSED]
* Review ~40 chats/week (30 auto-flagged edge cases + 10 random audits) to ensure our automated monitoring never drifts from Compliance standards.

---

## 5. Live Monitoring & Drift Detection (Post-Ship) [PROPOSED]

Once shipped, an AI assistant can silently get worse due to upstream model updates, policy document changes, seasonal spikes (e.g., salary-day EMI failures), or new user phrasing. We detect regressions across four layers:

| Layer | What We Monitor | Alert / Rollback Trigger |
|---|---|---|
| **1. Real-Time Hard Controls** *(Automated, Instant)* | • Backend waiver approval rate vs. block rate<br>• Total ₹ waived per hour/day<br>• Duplicate waiver attempts | **Auto-disable auto-waiver** if hourly ₹ waived exceeds 2× baseline or if backend blocks spike > 3× (indicating prompt/model drift). |
| **2. Daily Stratified LLM Audit** *(Automated, Daily)* | Score 1,000 redacted chats/day split across English, Hindi, Hinglish, and 100% of waiver chats for:<br>• Financial advice<br>• Unauthorized promises<br>• Account data accuracy | **Page on-call & hold changes** if financial advice flags exceed 0.1% or if Hindi pass rate drops > 2% below baseline. |
| **3. Operational & User Signals** *(Daily Dashboard)* | • Human escalation rate (overall & by language)<br>• 24-hour repeat-contact rate (customer came back because bot failed)<br>• CSAT / thumbs-down rate (split by EN vs. HI) | **Investigate within 24h** if Hindi escalation or repeat-contact rate rises > 15% relative to English. |
| **4. Regression & Drift Checks** *(Weekly)* | Re-run the fixed Golden Test Set weekly against the live model endpoint + 2-hour Compliance audit. | **Rollback to v1** if Golden Test Set scores drop on any safety or language slice. |

---

## 6. Key Assumptions & What I Left Out [PROPOSED]

### Explicit Assumptions
1. **Waiver Policy Is Codifiable:** I assumed the client's late-fee waiver policy has deterministic criteria (e.g., fee ≤ ₹1,000, 0 waivers in past 12 months, account not in legal/write-off status) that can be checked via backend APIs rather than subjective judgment.
2. **Hinglish Volume Is Significant:** Although the brief mentions English and Hindi [GIVEN], Indian consumer lending apps see heavy Romanized Hindi ("Hinglish"), so I treated it as a mandatory evaluation slice.
3. **Rollback & Feature Flags Exist:** I assumed engineering can toggle the auto-waiver feature independently from the conversational model, and route traffic by percentage (5% / 25% / 100%).
4. **PII Redaction Infrastructure:** I assumed basic regex/NER redaction is available in-house so no raw customer data leaves the client's secure environment.

### What I Intentionally Left Out (And Why)
* **Fine-tuning a Custom Model:** Unnecessary and too slow for a 3-week window; prompt + backend guardrail fixes solve the root causes faster and cheaper.
* **Measuring Every Possible NLP Metric (BLEU, ROUGE, Perplexity):** These do not correlate with compliance safety or lending accuracy. Binary pass/fail rubrics tied to business risk are far more actionable.
* **100% Human Review of Live Traffic:** Impossible at 40,000 chats/day and wastes expensive Compliance hours.
