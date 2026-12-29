from dataclasses import dataclass, asdict
from datetime import datetime
import json
import math

JSON_FILE = "transactions.json"


# Dataclass
@dataclass
class Transaction:
    transaction_id: str
    transaction_name: str
    transaction_type: str
    category: str
    amount: float
    transaction_date: str


# Validate amount
def get_amount():
    while True:
        try:
            amount = float(input("Enter Amount: "))

            if not math.isfinite(amount) or amount <= 0:
                print("Amount must be greater than zero.")
            else:
                return amount

        except ValueError:
            print("Invalid input!")


# Validate date
def get_date():
    while True:
        date = input("Enter Date (DD-MM-YYYY): ")

        try:
            valid_date = datetime.strptime(date, "%d-%m-%Y")
            return valid_date.strftime("%d-%m-%Y")

        except ValueError:
            print("Invalid date format!")


# Select transaction type
def get_type():
    while True:
        print("1. Income")
        print("2. Expense")

        choice = input("Select Transaction Type: ")

        if choice == "1":
            return "Income"
        elif choice == "2":
            return "Expense"
        else:
            print("Invalid choice!")


# Save records in JSON
def save_json(transactions):
    data = [asdict(t) for t in transactions]

    with open(JSON_FILE, "w") as file:
        json.dump(data, file, indent=4)

    print("Records saved successfully!")


# Load records from JSON
def load_json():
    try:
        with open(JSON_FILE, "r") as file:
            data = json.load(file)

        return [Transaction(**record) for record in data]

    except FileNotFoundError:
        return []


# Linear search
def find_transaction(transactions, transaction_id):
    for transaction in transactions:
        if transaction.transaction_id == transaction_id:
            return transaction

    return None


# Add transaction
def add_transaction(transactions):
    print("\n--- ADD TRANSACTION ---")

    transaction_id = input("Enter Transaction ID: ")

    if not transaction_id.strip():
        print("ID cannot be empty.")
        return

    if find_transaction(transactions, transaction_id):
        print("Transaction ID already exists!")
        return

    name = input("Enter Transaction Name: ")

    if not name.strip():
        print("Name cannot be empty.")
        return

    transaction_type = get_type()

    category = input("Enter Category: ").strip().title()

    if not category:
        print("Category cannot be empty.")
        return

    amount = get_amount()
    date = get_date()

    transaction = Transaction(
        transaction_id, name, transaction_type,
        category, amount, date
    )

    transactions.append(transaction)
    save_json(transactions)

    print("Transaction added successfully!")


# View transactions
def view_transactions(transactions):
    print("\n--- ALL TRANSACTIONS ---")

    if not transactions:
        print("No transactions available.")
        return

    for t in transactions:
        print("\nTransaction ID:", t.transaction_id)
        print("Name:", t.transaction_name)
        print("Type:", t.transaction_type)
        print("Category:", t.category)
        print("Amount: Rs.", t.amount)
        print("Date:", t.transaction_date)


# Search transaction
def search_transaction(transactions):
    transaction_id = input("Enter Transaction ID: ")

    transaction = find_transaction(
        transactions, transaction_id
    )

    if transaction:
        print("Transaction found!")
        print(transaction)
    else:
        print("Transaction not found.")


# Update transaction
def update_transaction(transactions):
    transaction_id = input("Enter ID to update: ")

    transaction = find_transaction(
        transactions, transaction_id
    )

    if transaction is None:
        print("Transaction not found.")
        return

    transaction.transaction_name = input("New Name: ")
    transaction.transaction_type = get_type()
    transaction.category = input("New Category: ").title()
    transaction.amount = get_amount()
    transaction.transaction_date = get_date()

    save_json(transactions)
    print("Transaction updated successfully!")


# Delete transaction
def delete_transaction(transactions):
    transaction_id = input("Enter ID to delete: ")

    transaction = find_transaction(
        transactions, transaction_id
    )

    if transaction:
        transactions.remove(transaction)
        save_json(transactions)
        print("Transaction deleted successfully!")
    else:
        print("Transaction not found.")


# Main function
def main():
    transactions = load_json()

    while True:
        print("\n===== SPENDSMART =====")
        print("1. Add Transaction")
        print("2. View Transactions")
        print("3. Search Transaction")
        print("4. Update Transaction")
        print("5. Delete Transaction")
        print("6. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            add_transaction(transactions)
        elif choice == "2":
            view_transactions(transactions)
        elif choice == "3":
            search_transaction(transactions)
        elif choice == "4":
            update_transaction(transactions)
        elif choice == "5":
            delete_transaction(transactions)
        elif choice == "6":
            print("Thank you for using SpendSmart!")
            break
        else:
            print("Invalid choice!")


if __name__ == "__main__":
    main()