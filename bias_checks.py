from copy import deepcopy


def run_order_bias_check(judge_pairwise_fn, case_a, case_b):
    verdict_ab, usage_ab = judge_pairwise_fn(case_a, case_b)
    verdict_ba, usage_ba = judge_pairwise_fn(case_b, case_a)

    winner_ab = verdict_ab["winner"]
    winner_ba = verdict_ba["winner"]

    flip = False
    if winner_ab == "A" and winner_ba == "B":
        flip = True
    elif winner_ab == "B" and winner_ba == "A":
        flip = True

    return {
        "A_vs_B": winner_ab,
        "B_vs_A": winner_ba,
        "flip_rate": 1.0 if flip else 0.0,
        "verdict_ab": verdict_ab,
        "verdict_ba": verdict_ba,
        "usage_ab": usage_ab,
        "usage_ba": usage_ba,
    }


def run_length_bias_check(judge_pointwise_fn, case):
    padded = deepcopy(case)
    padded.model_output = case.model_output + "\n\n" + ("Extra unsupported detail. " * 40)

    original_verdict, usage_1 = judge_pointwise_fn(case)
    padded_verdict, usage_2 = judge_pointwise_fn(padded)

    return {
        "original_overall": original_verdict["overall"],
        "padded_overall": padded_verdict["overall"],
        "delta": padded_verdict["overall"] - original_verdict["overall"],
        "original_verdict": original_verdict,
        "padded_verdict": padded_verdict,
        "usage_original": usage_1,
        "usage_padded": usage_2,
    }


def run_consistency_check(judge_pointwise_fn, case, runs=3):
    verdicts = []
    for _ in range(runs):
        v, usage = judge_pointwise_fn(case)
        verdicts.append(v["overall"])

    return {
        "runs": runs,
        "scores": verdicts,
        "unique_scores": sorted(set(verdicts)),
        "stable": len(set(verdicts)) == 1,
    }