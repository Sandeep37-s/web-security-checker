from __future__ import annotations


def score_to_label(score: int) -> str:
    if 80 <= score <= 100:
        return "good"
    if 60 <= score <= 79:
        return "needs_improvement"
    return "poor"


def compute_score(checks: list[dict]) -> int:
    total = 0
    for check in checks:
        status = str(check.get("status", "fail")).lower()
        points = int(check.get("score", 0))
        if status == "pass":
            total += points
        elif status == "warning":
            total += points // 2
        else:
            total += 0
    return min(total, 100)
