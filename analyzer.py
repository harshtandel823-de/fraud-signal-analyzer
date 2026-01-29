import csv
from datetime import datetime

transactions = []

with open("transactions.csv", mode="r") as file:
    reader = csv.DictReader(file)

    for row in reader:
        transaction = {
            "id": int(row["transaction_id"]),
            "amount": float(row["amount"]),
            "type": row["type"],
            "timestamp": datetime.strptime(
                row["timestamp"],
                "%Y-%m-%d %H:%M"
            )
        }

        transactions.append(transaction)

# Basic sanity checks
print("Total transactions loaded:", len(transactions))
print(transactions[0])
print(type(transactions[0]["timestamp"]))

risk_score = 0

for transaction in transactions:
    if transaction["amount"] > 10000:
        risk_score += 40
        print(
            f"Transaction ID {transaction['id']} flagged: "
            f"High amount ({transaction['amount']}) → risk +40"
        )

print("Final risk score:", risk_score)


# -------------------------
# Signal 2: Rapid debit frequency
# -------------------------

# Filter only debit transactions
debit_transactions = [
    tx for tx in transactions if tx["type"] == "debit"
]

# Sort debit transactions by timestamp
debit_transactions.sort(key=lambda x: x["timestamp"])

rapid_debit_flag = False

# Check any 5-minute window for 3 transactions
for i in range(len(debit_transactions) - 2):
    t1 = debit_transactions[i]["timestamp"]
    t3 = debit_transactions[i + 2]["timestamp"]

    time_diff_seconds = (t3 - t1).total_seconds()

    if time_diff_seconds <= 5 * 60:
        rapid_debit_flag = True
        break

if rapid_debit_flag:
    risk_score += 40
    print("Rapid debit frequency detected → risk +40")

# -------------------------
# Signal 3: Debit vs Credit imbalance
# -------------------------

total_debit = 0
total_credit = 0

for tx in transactions:
    if tx["type"] == "debit":
        total_debit += tx["amount"]
    elif tx["type"] == "credit":
        total_credit += tx["amount"]

# Avoid division by zero / empty credit case
if total_credit == 0 and total_debit > 0:
    imbalance_flag = True
elif total_credit > 0 and total_debit > 3 * total_credit:
    imbalance_flag = True
else:
    imbalance_flag = False

if imbalance_flag:
    risk_score += 20
    print(
        f"Debit/Credit imbalance detected "
        f"(debit={total_debit}, credit={total_credit}) → risk +20"
    )

print("Final risk score:", risk_score)

