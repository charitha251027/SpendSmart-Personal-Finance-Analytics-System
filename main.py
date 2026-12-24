from dataclasses import dataclass, asdict
from datetime import datetime
import json
import csv
import math
import pandas as pd


# File names
JSON_FILE = "transactions.json"
CSV_FILE = "transactions.csv"


# Lambda function
calculate_average = lambda total, count: total / count if count else 0


# Dataclass
@dataclass
class Transaction:
    transaction_id: str
    transaction_name: str
    transaction_type: str
    category: str
    amount: float
    transaction_date: str


# Function to accept valid amount
def get_amount():

    while True:
        try:
            amount = float(input("Enter Amount: "))

            if not math.isfinite(amount) or amount <= 0:
                print("Amount must be greater than zero.")
            else:
                return amount

        except ValueError:
            print("Invalid input! Enter a number.")


# Function to validate date
def get_date():

    while True:
        date = input("Enter Date (DD-MM-YYYY): ").strip()

        try:
            valid_date = datetime.strptime(date, "%d-%m-%Y")
            return valid_date.strftime("%d-%m-%Y")

        except ValueError:
            print("Invalid date format!")


# Function to select transaction type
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

    try:
        data = [
            asdict(transaction)
            for transaction in transactions
        ]

        with open(JSON_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        print("Records saved successfully!")
        return True

    except OSError as error:
        print("Error saving file:", error)
        return False


# Load records from JSON
def load_json():

    try:
        with open(JSON_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        transactions = []

        for record in data:
            transactions.append(Transaction(**record))

        print("Previous records loaded successfully!")

        return transactions

    except FileNotFoundError:
        print("Starting new transaction records.")
        return []

    except (json.JSONDecodeError, TypeError, ValueError) as error:
        print("Error loading file:", error)
        return None


# Linear search function
def find_transaction(transactions, transaction_id):

    for transaction in transactions:

        if transaction.transaction_id == transaction_id:
            return transaction

    return None


# Add transaction
def add_transaction(transactions):

    print("\n--- ADD TRANSACTION ---")

    transaction_id = input("Enter Transaction ID: ").strip()

    if not transaction_id:
        print("ID cannot be empty.")
        return

    if find_transaction(transactions, transaction_id):
        print("Transaction ID already exists!")
        return

    name = input("Enter Transaction Name: ").strip()

    if not name:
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
        transaction_id,
        name,
        transaction_type,
        category,
        amount,
        date
    )

    transactions.append(transaction)

    if save_json(transactions):
        print("Transaction added successfully!")
    else:
        transactions.pop()


# Display one transaction
def display_transaction(transaction):

    print("\nTransaction ID:", transaction.transaction_id)
    print("Name:", transaction.transaction_name)
    print("Type:", transaction.transaction_type)
    print("Category:", transaction.category)
    print(f"Amount: Rs. {transaction.amount:.2f}")
    print("Date:", transaction.transaction_date)

    print("-" * 50)


# View all transactions
def view_transactions(transactions):

    print("\n--- ALL TRANSACTIONS ---")

    if not transactions:
        print("No transactions available.")
        return

    for transaction in transactions:
        display_transaction(transaction)


# Search transaction
def search_transaction(transactions):

    transaction_id = input(
        "Enter Transaction ID to search: "
    ).strip()

    transaction = find_transaction(
        transactions, transaction_id
    )

    if transaction:
        print("Transaction found!")
        display_transaction(transaction)

    else:
        print("Transaction not found.")


# Update transaction
def update_transaction(transactions):

    transaction_id = input(
        "Enter Transaction ID to update: "
    ).strip()

    transaction = find_transaction(
        transactions, transaction_id
    )

    if transaction is None:
        print("Transaction not found.")
        return

    print("\nEnter New Details")

    name = input("Enter New Name: ").strip()

    if not name:
        print("Name cannot be empty.")
        return

    transaction_type = get_type()

    category = input("Enter New Category: ").strip().title()

    if not category:
        print("Category cannot be empty.")
        return

    amount = get_amount()
    date = get_date()

    old_data = asdict(transaction)

    transaction.transaction_name = name
    transaction.transaction_type = transaction_type
    transaction.category = category
    transaction.amount = amount
    transaction.transaction_date = date

    if save_json(transactions):
        print("Transaction updated successfully!")

    else:
        for key, value in old_data.items():
            setattr(transaction, key, value)


# Delete transaction
def delete_transaction(transactions):

    transaction_id = input(
        "Enter Transaction ID to delete: "
    ).strip()

    transaction = find_transaction(
        transactions, transaction_id
    )

    if transaction is None:
        print("Transaction not found.")
        return

    index = transactions.index(transaction)

    transactions.remove(transaction)

    if save_json(transactions):
        print("Transaction deleted successfully!")

    else:
        transactions.insert(index, transaction)


# Calculate income and expenses
def calculate_totals(transactions):

    income = sum(
        transaction.amount
        for transaction in transactions
        if transaction.transaction_type == "Income"
    )

    expenses = sum(
        transaction.amount
        for transaction in transactions
        if transaction.transaction_type == "Expense"
    )

    return income, expenses


# Daily financial report
def daily_report(transactions):

    print("\n--- DAILY FINANCIAL REPORT ---")

    date = get_date()

    # List comprehension
    result = [
        transaction for transaction in transactions
        if transaction.transaction_date == date
    ]

    if not result:
        print("No transactions found.")
        return

    for transaction in result:
        display_transaction(transaction)

    income, expenses = calculate_totals(result)

    print(f"Daily Income: Rs. {income:.2f}")
    print(f"Daily Expenses: Rs. {expenses:.2f}")
    print(f"Daily Balance: Rs. {income - expenses:.2f}")


# Monthly financial report
def monthly_report(transactions):

    month = input("Enter Month (MM-YYYY): ").strip()

    try:
        valid_month = datetime.strptime(
            month, "%m-%Y"
        ).strftime("%m-%Y")

    except ValueError:
        print("Invalid month format!")
        return

    result = [
        transaction for transaction in transactions
        if datetime.strptime(
            transaction.transaction_date,
            "%d-%m-%Y"
        ).strftime("%m-%Y") == valid_month
    ]

    if not result:
        print("No transactions found.")
        return

    print("\n--- MONTHLY FINANCIAL REPORT ---")

    for transaction in result:
        display_transaction(transaction)

    income, expenses = calculate_totals(result)

    savings = income - expenses

    print(f"Monthly Income: Rs. {income:.2f}")
    print(f"Monthly Expenses: Rs. {expenses:.2f}")
    print(f"Monthly Savings: Rs. {savings:.2f}")


# Personal finance summary
def financial_summary(transactions):

    if not transactions:
        print("No transaction records available.")
        return

    income, expenses = calculate_totals(transactions)

    savings = income - expenses

    expense_list = [
        transaction.amount
        for transaction in transactions
        if transaction.transaction_type == "Expense"
    ]

    average = calculate_average(
        expenses, len(expense_list)
    )

    print("\n--- FINANCIAL SUMMARY ---")

    print("Total Transactions:", len(transactions))

    print(f"Total Income: Rs. {income:.2f}")

    print(f"Total Expenses: Rs. {expenses:.2f}")

    print(f"Total Savings: Rs. {savings:.2f}")

    print(f"Average Expense: Rs. {average:.2f}")

    if income > 0:

        savings_rate = (savings / income) * 100

        print(f"Savings Rate: {savings_rate:.2f}%")

    if expense_list:

        highest = max(expense_list)

        print(f"Highest Expense: Rs. {highest:.2f}")


# Category-wise expense analysis
def category_summary(transactions):

    category_totals = {}

    for transaction in transactions:

        if transaction.transaction_type == "Expense":

            category = transaction.category

            if category in category_totals:
                category_totals[category] += transaction.amount

            else:
                category_totals[category] = transaction.amount

    print("\n--- CATEGORY-WISE EXPENSE REPORT ---")

    if not category_totals:
        print("No expenses available.")
        return

    for category, total in category_totals.items():

        print(f"{category}: Rs. {total:.2f}")


# Budget analysis
def budget_summary(transactions):

    print("\n--- BUDGET ANALYSIS ---")

    budget = get_amount()

    income, expenses = calculate_totals(transactions)

    remaining = budget - expenses

    print(f"Total Budget: Rs. {budget:.2f}")

    print(f"Total Expenses: Rs. {expenses:.2f}")

    print(f"Remaining Budget: Rs. {remaining:.2f}")

    if expenses <= budget:
        print("Status: Within Budget")

    else:
        print("Status: Budget Exceeded")


# Export records to CSV
def export_csv(transactions):

    if not transactions:
        print("No records available to export.")
        return

    try:
        with open(
            CSV_FILE, "w",
            newline="",
            encoding="utf-8"
        ) as file:

            fieldnames = [
                "transaction_id",
                "transaction_name",
                "transaction_type",
                "category",
                "amount",
                "transaction_date"
            ]

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()

            for transaction in transactions:
                writer.writerow(asdict(transaction))

        print("CSV dataset exported successfully!")

    except OSError as error:
        print("Error exporting CSV:", error)


# View CSV dataset using Pandas
def view_csv_dataset():

    try:
        df = pd.read_csv(CSV_FILE)

        print("\n--- TRANSACTION CSV DATASET ---")

        print(df)

        print("Total Records:", len(df))

        print("Total Columns:", len(df.columns))

        print("Column Names:")
        print(df.columns.tolist())

    except FileNotFoundError:
        print("Export CSV dataset first.")

    except (
        pd.errors.EmptyDataError,
        pd.errors.ParserError
    ) as error:

        print("Error reading CSV:", error)


# View JSON dataset using Pandas
def view_json_dataset():

    try:
        df = pd.read_json(
            JSON_FILE,
            convert_dates=False
        )

        print("\n--- TRANSACTION JSON DATASET ---")

        print(df)

        print("Total Records:", len(df))

        print("Total Columns:", len(df.columns))

        print("Column Names:")
        print(df.columns.tolist())

    except FileNotFoundError:
        print("JSON file not found.")

    except (ValueError, TypeError) as error:
        print("Error reading JSON:", error)


# Main function
def main():

    transactions = load_json()

    if transactions is None:
        print("Program stopped to protect existing data.")
        return

    while True:

        print("\n" + "=" * 55)

        print("                   SPENDSMART")

        print("       Personal Finance Analytics System")

        print("=" * 55)

        print("1. Add Transaction")
        print("2. View All Transactions")
        print("3. Search Transaction")
        print("4. Update Transaction")
        print("5. Delete Transaction")
        print("6. Daily Financial Report")
        print("7. Monthly Financial Report")
        print("8. Financial Summary")
        print("9. Category-wise Expense Report")
        print("10. Budget Analysis")
        print("11. Export Dataset to CSV")
        print("12. View CSV Dataset using Pandas")
        print("13. View JSON Dataset using Pandas")
        print("14. Exit")

        choice = input("\nEnter your choice: ").strip()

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
            daily_report(transactions)

        elif choice == "7":
            monthly_report(transactions)

        elif choice == "8":
            financial_summary(transactions)

        elif choice == "9":
            category_summary(transactions)

        elif choice == "10":
            budget_summary(transactions)

        elif choice == "11":
            export_csv(transactions)

        elif choice == "12":
            view_csv_dataset()

        elif choice == "13":
            view_json_dataset()

        elif choice == "14":
            print("\nThank you for using SpendSmart!")
            break

        else:
            print("Invalid choice! Select 1 to 14.")


# Program execution
if __name__ == "__main__":
    main()