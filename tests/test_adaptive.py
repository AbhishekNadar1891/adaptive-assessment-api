from app.adaptive import irt_probability, recommended_target_difficulty, update_ability


def test_probability_balances_equal_ability_and_difficulty():
    assert round(irt_probability(0.5, 0.5), 2) == 0.50


def test_correct_answer_increases_ability():
    assert update_ability(0.5, 0.5, True) > 0.5


def test_incorrect_answer_decreases_ability():
    assert update_ability(0.5, 0.5, False) < 0.5


def test_recommended_difficulty_moves_in_direction_of_outcome():
    assert recommended_target_difficulty(0.5, True) > 0.5
    assert recommended_target_difficulty(0.5, False) < 0.5
