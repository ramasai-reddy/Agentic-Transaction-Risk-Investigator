from app.services.rules_engine import evaluate_rules, calculate_rule_score

def test_evaluate_rules_returns_list():
    row = {
        "amount": 6000,
        "hour_of_day": 2,
        "is_off_hours": 1,
        "is_high_amount": 1,
        "rounded_amount_flag": 1,
        "amount_deviation_from_customer_avg": 5000,
        "is_new_merchant": 1,
        "is_unusual_category": 1,
        "is_location_mismatch": 1,
        "customer_avg_amount": 200,
    }

    rules = evaluate_rules(row)
    assert isinstance(rules, list)
    assert len(rules) > 0

def test_calculate_rule_score():
    rules = [
        {"rule_name": "A", "description": "x", "weight": 2},
        {"rule_name": "B", "description": "y", "weight": 3},
    ]
    assert calculate_rule_score(rules) == 5