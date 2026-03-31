def evaluate_rules(row):
    triggered_rules = []

    amount = float(row.get("amount", 0))
    hour_of_day = int(row.get("hour_of_day", 12))
    is_off_hours = int(row.get("is_off_hours", 0))
    is_high_amount = int(row.get("is_high_amount", 0))
    rounded_amount_flag = int(row.get("rounded_amount_flag", 0))
    deviation = float(row.get("amount_deviation_from_customer_avg", 0))
    is_new_merchant = int(row.get("is_new_merchant", 0))
    is_unusual_category = int(row.get("is_unusual_category", 0))
    is_location_mismatch = int(row.get("is_location_mismatch", 0))
    customer_avg_amount = float(row.get("customer_avg_amount", 0))

    if is_off_hours == 1 and amount > 500:
        triggered_rules.append({
            "rule_name": "OFF_HOURS_HIGH_VALUE",
            "description": "Transaction occurred during off-hours and exceeds $500.",
            "weight": 3
        })

    if is_high_amount == 1:
        triggered_rules.append({
            "rule_name": "HIGH_AMOUNT",
            "description": "Transaction amount is within the top spending range for the uploaded dataset.",
            "weight": 2
        })

    if rounded_amount_flag == 1 and amount >= 1000:
        triggered_rules.append({
            "rule_name": "ROUNDED_LARGE_AMOUNT",
            "description": "Transaction is a large suspiciously rounded amount.",
            "weight": 2
        })

    if amount >= 5000:
        triggered_rules.append({
            "rule_name": "VERY_HIGH_VALUE",
            "description": "Transaction amount exceeds the very high value threshold of $5000.",
            "weight": 3
        })

    if hour_of_day >= 0 and hour_of_day <= 4:
        triggered_rules.append({
            "rule_name": "LATE_NIGHT_ACTIVITY",
            "description": "Transaction occurred during late-night hours.",
            "weight": 1
        })

    if customer_avg_amount > 0 and amount > (customer_avg_amount * 3):
        triggered_rules.append({
            "rule_name": "CUSTOMER_SPEND_SPIKE",
            "description": "Transaction amount is more than three times the customer's average spend.",
            "weight": 3
        })

    if deviation > 1000:
        triggered_rules.append({
            "rule_name": "LARGE_DEVIATION_FROM_CUSTOMER_AVG",
            "description": "Transaction amount is significantly above the customer's normal spending behavior.",
            "weight": 2
        })

    if is_new_merchant == 1 and amount > 1000:
        triggered_rules.append({
            "rule_name": "NEW_MERCHANT_HIGH_VALUE",
            "description": "High-value transaction with a merchant not previously seen in this dataset.",
            "weight": 2
        })

    if is_unusual_category == 1 and amount > 500:
        triggered_rules.append({
            "rule_name": "UNUSUAL_CATEGORY_SPEND",
            "description": "Customer made a relatively high-value transaction in a rarely used category.",
            "weight": 2
        })

    if is_location_mismatch == 1 and amount > 500:
        triggered_rules.append({
            "rule_name": "LOCATION_MISMATCH",
            "description": "Transaction location differs from the customer's common location pattern.",
            "weight": 2
        })

    return triggered_rules


def calculate_rule_score(triggered_rules):
    return sum(rule["weight"] for rule in triggered_rules)

def extract_rule_names(triggered_rules):
    return [rule["rule_name"] for rule in triggered_rules]

def extract_rule_descriptions(triggered_rules):
    return [rule["description"] for rule in triggered_rules]