"""A constructed teaching example: what an assistant returned when asked for "a
function that totals a week of expense lines and lists the lines that need a receipt
(over $75)." The amounts come from a CSV file, so they are text. It runs. Explain what
it does before you trust it."""


def summarize(lines, receipt_limit=75):
    total = 0
    needs_receipt = []
    for line in lines:
        total += float(line["amount"])
        if line["amount"] > str(receipt_limit):
            needs_receipt.append(line["id"])
    return round(total, 2), needs_receipt


if __name__ == "__main__":
    week = [
        {"id": "X-0101", "amount": "189.00"},
        {"id": "X-0102", "amount": "58.00"},
        {"id": "X-0103", "amount": "500.00"},
        {"id": "X-0104", "amount": "512.40"},
        {"id": "X-0105", "amount": "75.00"},
        {"id": "X-0106", "amount": "9.50"},
    ]
    print(summarize(week))
