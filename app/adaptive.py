import math


def clamp(value: float, lower: float = 0.0, upper: float = 1.0) -> float:
    return max(lower, min(upper, value))


def irt_probability(ability: float, difficulty: float) -> float:
    logit = (ability - difficulty) * 5.0
    return 1.0 / (1.0 + math.exp(-logit))


def update_ability(ability: float, difficulty: float, is_correct: bool, learning_rate: float = 0.18) -> float:
    expected = irt_probability(ability, difficulty)
    observed = 1.0 if is_correct else 0.0
    updated = ability + learning_rate * (observed - expected)
    return clamp(updated, 0.0, 1.0)


def recommended_target_difficulty(ability: float, was_correct: bool) -> float:
    step = 0.08 if was_correct else -0.08
    return clamp(ability + step, 0.1, 1.0)
