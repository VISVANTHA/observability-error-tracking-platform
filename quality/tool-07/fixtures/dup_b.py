def process_order(order):
    total = 0
    for item in order:
        total += item["price"] * item["qty"]
    return total
