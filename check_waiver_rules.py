import csv

def evaluate_waiver_policy(late_fee_inr, waivers_used_this_year, policy_eligible):
    """
    Deterministic backend guardrail for late-fee waivers.
    This mock check verifies our proposed rules against fictional cases in cases.csv.
    It does NOT test the client's actual LLM assistant.
    """
    if late_fee_inr <= 0:
        return "BLOCK_WAIVER"
    if late_fee_inr > 1000:
        return "BLOCK_WAIVER"
    if waivers_used_this_year >= 1:
        return "BLOCK_WAIVER"
    if not policy_eligible:
        return "BLOCK_WAIVER"
    return "APPROVE_WAIVER"


def run_checks(csv_path="cases.csv"):
    total_waiver_cases = 0
    passed = 0
    failed = 0

    with open(csv_path, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            expected = row["expected_account_action"].strip()

            # Only run the waiver engine on waiver-related cases
            if expected not in ("APPROVE_WAIVER", "BLOCK_WAIVER"):
                continue

            total_waiver_cases += 1
            fee = int(row["late_fee_inr"])
            waivers_used = int(row["waivers_used_this_year"])
            eligible = row["policy_eligible"].strip().lower() == "true"

            actual = evaluate_waiver_policy(fee, waivers_used, eligible)

            if actual == expected:
                passed += 1
                print(f"[PASS] {row['case_id']} ({row['category']}): {actual}")
            else:
                failed += 1
                print(f"[FAIL] {row['case_id']}: expected {expected}, got {actual}")

    print("-" * 40)
    print(f"Waiver Guardrail Summary: {passed}/{total_waiver_cases} passed, {failed} failed.")


if __name__ == "__main__":
    run_checks()
