import argparse
import csv
import json
from pathlib import Path

import yaml

from schema import TestCase
from judge_client import judge_pointwise, judge_pairwise
from bias_checks import run_order_bias_check, run_length_bias_check, run_consistency_check


def load_suite(path: str):
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or []
    return [TestCase.model_validate(item) for item in data]


def compare_suites(suite_a, suite_b):
    map_b = {case.id: case for case in suite_b}
    results = []

    for case_a in suite_a:
        if case_a.id not in map_b:
            continue

        case_b = map_b[case_a.id]

        verdict, usage = judge_pairwise(case_a, case_b)
        order_bias = run_order_bias_check(judge_pairwise, case_a, case_b)

        results.append(
            {
                "id": case_a.id,
                "winner": verdict["winner"],
                "reason": verdict["overall_reason"],
                "order_flip_rate": order_bias["flip_rate"],
                "tokens": usage["total_tokens"],
                "latency_ms": usage["latency_ms"],
            }
        )

    return results


def run_pointwise_suite(suite):
    results = []
    for case in suite:
        verdict, usage = judge_pointwise(case)
        length_bias = run_length_bias_check(judge_pointwise, case)
        consistency = run_consistency_check(judge_pointwise, case, runs=3)

        results.append(
            {
                "id": case.id,
                "overall": verdict["overall"],
                "decision": verdict["decision"],
                "length_delta": length_bias["delta"],
                "stable": consistency["stable"],
                "scores": consistency["scores"],
                "tokens": usage["total_tokens"],
                "latency_ms": usage["latency_ms"],
            }
        )
    return results


def save_json(path: str, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def save_csv(path: str, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("suite_a")
    parser.add_argument("suite_b", nargs="?", default=None)
    args = parser.parse_args()

    suite_a = load_suite(args.suite_a)

    if args.suite_b:
        suite_b = load_suite(args.suite_b)
        results = compare_suites(suite_a, suite_b)
        save_json("reports/pairwise_report.json", results)
        save_csv("reports/pairwise_report.csv", results)

        wins_a = sum(1 for r in results if r["winner"] == "A")
        wins_b = sum(1 for r in results if r["winner"] == "B")
        ties = sum(1 for r in results if r["winner"] == "tie")

        print("\nPairwise comparison complete")
        print(f"A wins: {wins_a}")
        print(f"B wins: {wins_b}")
        print(f"Ties:   {ties}")
        print("Saved: reports/pairwise_report.json and .csv")
    else:
        results = run_pointwise_suite(suite_a)
        save_json("reports/pointwise_report.json", results)
        save_csv("reports/pointwise_report.csv", results)

        print("\nPointwise evaluation complete")
        print("Saved: reports/pointwise_report.json and .csv")


if __name__ == "__main__":
    main()