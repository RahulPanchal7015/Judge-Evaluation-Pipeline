import json
import os
import re
import time
from pathlib import Path
from typing import Tuple, Dict, Any

from groq import Groq

from config import settings
from schema import PointwiseVerdict, PairwiseVerdict
from prompts import build_pointwise_prompt, build_pairwise_prompt


client = Groq(api_key=settings.groq_api_key)


def _extract_json(raw: str) -> Dict[str, Any]:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
    return {"_parse_error": True, "_raw": raw}


def _log_audit(record: dict) -> None:
    Path("logs").mkdir(parents=True, exist_ok=True)
    with open(settings.log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def call_judge(prompt: str, model: str | None = None) -> Tuple[dict, dict, str]:
    model = model or settings.judge_model
    start = time.time()

    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a careful, impartial evaluator."},
            {"role": "user", "content": prompt},
        ],
        temperature=0,
        response_format={"type": "json_object"},
    )

    elapsed_ms = round((time.time() - start) * 1000, 2)
    raw = resp.choices[0].message.content or ""
    parsed = _extract_json(raw)

    usage = {
        "prompt_tokens": getattr(resp.usage, "prompt_tokens", None),
        "completion_tokens": getattr(resp.usage, "completion_tokens", None),
        "total_tokens": getattr(resp.usage, "total_tokens", None),
        "latency_ms": elapsed_ms,
    }

    _log_audit(
        {
            "model": model,
            "usage": usage,
            "raw_response": raw,
            "parsed_response": parsed,
        }
    )

    return parsed, usage, raw


def judge_pointwise(case) -> tuple[dict, dict]:
    prompt = build_pointwise_prompt(case)
    parsed, usage, raw = call_judge(prompt)

    verdict = PointwiseVerdict.model_validate(parsed)
    return verdict.model_dump(), usage


def judge_pairwise(case_a, case_b) -> tuple[dict, dict]:
    prompt = build_pairwise_prompt(case_a, case_b)
    parsed, usage, raw = call_judge(prompt)

    verdict = PairwiseVerdict.model_validate(parsed)
    return verdict.model_dump(), usage