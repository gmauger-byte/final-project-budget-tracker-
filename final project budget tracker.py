# Budget Tracker - A simple command-line personal budget tracker.

import csv
import datetime



def add_transaction(transactions):
    """Prompt user and add a transaction dict to transactions list."""
    date_str = input("Date (YYYY-MM-DD) [default today]: ").strip()
    if not date_str:
        date_str = datetime.date.today().isoformat()
    desc = input("Description: ").strip() or "No description"
    category = input("Category (e.g., Food, Rent, Income): ").strip() or "Misc"
    # Ask whether this is a deposit or a withdrawal
    while True:
        tx_type = input("Type - deposit (d) or withdraw (w) [default d]: ").strip().lower()
        if tx_type in ("d", "w", ""):
            break
        print("Please enter 'd' for deposit or 'w' for withdraw.")
    is_withdraw = (tx_type == "w")
    while True:
        amt_str = input("Amount (enter a number, e.g. 12.50): ").strip()
        try:
            amount = float(amt_str)
            # normalize sign: treat entered value as positive amount, flip sign if withdrawal
            if is_withdraw and amount > 0:
                amount = -amount
            break
        except ValueError:
            print("Invalid amount. Please enter a number (e.g., 12.50).")
    # simple id assignment: next integer
    next_id = (transactions[-1]["id"] + 1) if transactions else 1
    transactions.append({"id": next_id, "date": date_str, "desc": desc, "category": category, "amount": amount})
    print(f"Added transaction #{next_id}.")

def remove_transaction(transactions):
    """Remove transaction by id."""
    if not transactions:
        print("No transactions to remove.")
        return
    try:
        tid = int(input("Enter transaction ID to remove: ").strip())
    except ValueError:
        print("Invalid ID.")
        return
    for i, t in enumerate(transactions):
        if t["id"] == tid:
            confirm = input(f"Remove #{tid} {t['desc']} {t['amount']:.2f}? (y/N): ").lower()
            if confirm == "y":
                transactions.pop(i)
                print(f"Transaction #{tid} removed.")
            else:
                print("Cancelled.")
            return
    print("Transaction ID not found.")

def list_transactions(transactions, show_limit=0):
    """Display transactions in a formatted table. show_limit=0 => all."""
    if not transactions:
        print("No transactions.")
        return
    to_show = transactions if show_limit <= 0 else transactions[-show_limit:]
    print("-" * 72)
    print(f"{'ID':>3}  {'Date':10}  {'Category':12}  {'Amount':>10}  Description")
    print("-" * 72)
    for t in to_show:
        print(f"{t['id']:>3}  {t['date']:10}  {t['category'][:12]:12}  {t['amount']:10.2f}  {t['desc']}")
    print("-" * 72)

def summarize(transactions):
    """Process transactions and return summary (income, expenses, net, by-category)."""
    total_income = sum(t["amount"] for t in transactions if t["amount"] > 0)
    total_expenses = sum(t["amount"] for t in transactions if t["amount"] < 0)
    net = total_income + total_expenses
    # group by category
    by_cat = {}
    for t in transactions:
        by_cat.setdefault(t["category"], 0.0)
        by_cat[t["category"]] += t["amount"]
    return {"income": total_income, "expenses": total_expenses, "net": net, "by_category": by_cat}

def print_summary(summary):
    """Display the summary returned by summarize() in a readable way."""
    print("\nBudget Summary")
    print("=" * 40)
    print(f"Total income : {summary['income']:10.2f}")
    print(f"Total expense: {summary['expenses']:10.2f}")
    print(f"Net balance  : {summary['net']:10.2f}")
    print("\nBy category:")
    for cat, amt in sorted(summary["by_category"].items(), key=lambda x: -abs(x[1])):
        print(f"  {cat:12} : {amt:10.2f}")
    print("=" * 40 + "\n")

def save_transactions(transactions, filename="budget.csv"):
    """Save transactions to CSV with basic exception handling."""
    try:
        with open(filename, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["id", "date", "desc", "category", "amount"])
            writer.writeheader()
            for t in transactions:
                writer.writerow(t)
        print(f"Saved {len(transactions)} transactions to {filename}.")
    except IOError as e:
        print("Failed to save file:", e)

def load_transactions(filename="budget.csv"):
    """Load transactions from CSV (returns list). Handles file-not-found gracefully."""
    transactions = []
    try:
        with open(filename, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    transactions.append({
                        "id": int(row["id"]),
                        "date": row["date"],
                        "desc": row["desc"],
                        "category": row["category"],
                        "amount": float(row["amount"]),
                    })
                except (KeyError, ValueError):
                    # skip malformed rows
                    continue
        print(f"Loaded {len(transactions)} transactions from {filename}.")
    except FileNotFoundError:
        print(f"No save file found at {filename}. Starting with empty ledger.")
    except IOError as e:
        print("Failed to load file:", e)
    return transactions

def main():
    transactions = load_transactions()
    actions = {
        "a": ("Add transaction", add_transaction),
        "r": ("Remove transaction", remove_transaction),
        "l": ("List transactions", lambda tx: list_transactions(tx, show_limit=0)),
        "s": ("Show summary", lambda tx: print_summary(summarize(tx))),
        "t": ("Show last 5 transactions", lambda tx: list_transactions(tx, show_limit=5)),
        "w": ("Write to file", save_transactions),
    }
    try:
        while True:
            print("\nMenu:")
            for k, (desc, _) in sorted(actions.items()):
                print(f"  [{k}] {desc}")
            print("  [q] Quit")
            choice = input("Choose an option: ").strip().lower()
            if choice == "q":
                confirm = input("Save before exit? (Y/n): ").strip().lower()
                if confirm != "n":
                    save_transactions(transactions)
                print("Goodbye.")
                break
            action = actions.get(choice)
            if action:
                # call the function, passing the transactions list
                action[1](transactions)
            else:
                print("Unknown option. Please choose again.")
    except KeyboardInterrupt:
        print("\nInterrupted. Exiting without changes.")
    except Exception as e:
        print("An unexpected error occurred:", e)

if __name__ == "__main__":
    main()

