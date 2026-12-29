from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
import json
import math
import time
import numpy as np
import pandas as pd


# File Names
JSON_FILE = Path("transactions.json")
CSV_FILE = Path("transactions.csv")


# Lambda Function
calculate_average = lambda total, count: total / count if count else 0


# Transaction Dataclass
@dataclass
class Transaction:
    transaction_id: str
    transaction_name: str
    transaction_type: str
    category: str
    amount: float
    transaction_date: str


# Input Validation
def get_amount():
    while True:
        try:
            amount = float(input("Enter Amount: "))

            if math.isfinite(amount) and amount > 0:
                return amount

            print("Amount must be greater than zero.")

        except ValueError:
            print("Enter a valid amount.")


def get_date():
    while True:
        date = input("Enter Date (DD-MM-YYYY): ").strip()

        try:
            return datetime.strptime(
                date, "%d-%m-%Y"
            ).strftime("%d-%m-%Y")

        except ValueError:
            print("Invalid date. Use DD-MM-YYYY.")


def get_type():
    while True:
        transaction_type = input(
            "Enter Type (Income/Expense): "
        ).strip().capitalize()

        if transaction_type in ["Income", "Expense"]:
            return transaction_type

        print("Enter Income or Expense.")


# JSON File Handling
def load_json():
    if not JSON_FILE.exists():
        return []

    try:
        with JSON_FILE.open("r", encoding="utf-8") as file:
            records = json.load(file)

        if not isinstance(records, list):
            print("Invalid JSON file format.")
            return None

        required_fields = {
            "transaction_id",
            "transaction_name",
            "transaction_type",
            "category",
            "amount",
            "transaction_date"
        }

        valid_records = []

        for record in records:
            try:
                if not isinstance(record, dict):
                    continue

                if not required_fields.issubset(record):
                    continue

                transaction_id = str(record["transaction_id"]).strip()
                name = str(record["transaction_name"]).strip()
                transaction_type = str(
                    record["transaction_type"]
                ).strip().capitalize()
                category = str(record["category"]).strip()

                amount = float(record["amount"])

                date = datetime.strptime(
                    str(record["transaction_date"]),
                    "%d-%m-%Y"
                ).strftime("%d-%m-%Y")

                if (
                    transaction_id
                    and name
                    and category
                    and transaction_type in ["Income", "Expense"]
                    and math.isfinite(amount)
                    and amount > 0
                ):
                    valid_records.append({
                        "transaction_id": transaction_id,
                        "transaction_name": name,
                        "transaction_type": transaction_type,
                        "category": category,
                        "amount": amount,
                        "transaction_date": date
                    })

            except (ValueError, TypeError):
                continue

        if len(valid_records) != len(records):
            print("Warning: Some invalid JSON records were skipped.")

        return valid_records

    except (json.JSONDecodeError, OSError) as error:
        print("JSON reading error:", error)
        return None


# Export JSON Records to CSV
def export_csv(transactions=None):
    if transactions is None:
        transactions = load_json()

    if transactions is None:
        return False

    try:
        columns = [
            "transaction_id",
            "transaction_name",
            "transaction_type",
            "category",
            "amount",
            "transaction_date"
        ]

        df = pd.DataFrame(transactions, columns=columns)
        df.to_csv(CSV_FILE, index=False)

        print("CSV file exported successfully!")
        return True

    except (OSError, ValueError) as error:
        print("CSV export error:", error)
        return False


# Save JSON and Keep CSV Updated
def save_json(transactions):
    try:
        with JSON_FILE.open("w", encoding="utf-8") as file:
            json.dump(transactions, file, indent=4)

        print("JSON file saved successfully!")

        if not export_csv(transactions):
            print("Warning: CSV file could not be updated.")

        return True

    except OSError as error:
        print("JSON saving error:", error)
        return False


# Linear Search
def find_transaction(transactions, transaction_id):
    for transaction in transactions:
        if transaction["transaction_id"] == transaction_id:
            return transaction

    return None


# Add Transaction
def add_transaction():
    transactions = load_json()

    if transactions is None:
        return

    print("\n========== ADD TRANSACTION ==========")

    transaction_id = input("Enter Transaction ID: ").strip()

    if not transaction_id:
        print("Transaction ID cannot be empty.")
        return

    if find_transaction(transactions, transaction_id):
        print("Transaction ID already exists.")
        return

    name = input("Enter Transaction Name: ").strip()

    if not name:
        print("Transaction name cannot be empty.")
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

    transactions.append(asdict(transaction))

    if save_json(transactions):
        print("Transaction added successfully!")


# View All Transactions
def view_transactions():
    transactions = load_json()

    if transactions is None:
        return

    if not transactions:
        print("No transactions found.")
        return

    print("\n========== ALL TRANSACTIONS ==========")

    for t in transactions:
        print("\nTransaction ID:", t["transaction_id"])
        print("Transaction Name:", t["transaction_name"])
        print("Transaction Type:", t["transaction_type"])
        print("Category:", t["category"])
        print("Amount:", t["amount"])
        print("Date:", t["transaction_date"])


# Search Transaction
def search_transaction():
    transactions = load_json()

    if transactions is None:
        return

    search_id = input("Enter Transaction ID: ").strip()

    transaction = find_transaction(transactions, search_id)

    if transaction:
        print("\nTransaction Found!")
        print(transaction)
    else:
        print("Transaction not found.")


# Update Transaction
def update_transaction():
    transactions = load_json()

    if transactions is None:
        return

    update_id = input("Enter Transaction ID to update: ").strip()

    transaction = find_transaction(transactions, update_id)

    if transaction is None:
        print("Transaction not found.")
        return

    old_data = transaction.copy()

    print("Enter new transaction details:")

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

    transaction.update({
        "transaction_name": name,
        "transaction_type": transaction_type,
        "category": category,
        "amount": amount,
        "transaction_date": date
    })

    if save_json(transactions):
        print("Transaction updated successfully!")
    else:
        transaction.update(old_data)


# Delete Transaction
def delete_transaction():
    transactions = load_json()

    if transactions is None:
        return

    delete_id = input("Enter Transaction ID to delete: ").strip()

    transaction = find_transaction(transactions, delete_id)

    if transaction is None:
        print("Transaction not found.")
        return

    transactions.remove(transaction)

    if save_json(transactions):
        print("Transaction deleted successfully!")


# Calculate Income and Expenses
def calculate_totals(transactions):
    income = sum(
        t["amount"] for t in transactions
        if t["transaction_type"] == "Income"
    )

    expenses = sum(
        t["amount"] for t in transactions
        if t["transaction_type"] == "Expense"
    )

    return income, expenses


# Daily and Monthly Reports
def financial_reports():
    transactions = load_json()

    if transactions is None or not transactions:
        print("No transactions available.")
        return

    choice = input(
        "Enter D for Daily Report or M for Monthly Report: "
    ).strip().upper()

    if choice == "D":
        report_date = get_date()

        filtered = [
            t for t in transactions
            if t["transaction_date"] == report_date
        ]

        title = "DAILY REPORT"

    elif choice == "M":
        report_month = input("Enter Month (MM-YYYY): ").strip()

        try:
            datetime.strptime(report_month, "%m-%Y")
        except ValueError:
            print("Invalid month format.")
            return

        filtered = [
            t for t in transactions
            if datetime.strptime(
                t["transaction_date"], "%d-%m-%Y"
            ).strftime("%m-%Y") == report_month
        ]

        title = "MONTHLY REPORT"

    else:
        print("Invalid choice.")
        return

    income, expenses = calculate_totals(filtered)

    print("\n==========", title, "==========")
    print("Total Income:", income)
    print("Total Expenses:", expenses)
    print("Savings:", income - expenses)


# Financial Summary
def financial_summary():
    transactions = load_json()

    if transactions is None or not transactions:
        print("No transactions available.")
        return

    income, expenses = calculate_totals(transactions)

    expense_list = [
        t["amount"] for t in transactions
        if t["transaction_type"] == "Expense"
    ]

    average = calculate_average(
        sum(expense_list), len(expense_list)
    )

    savings = income - expenses

    savings_rate = (
        (savings / income) * 100 if income > 0 else 0
    )

    print("\n========== FINANCIAL SUMMARY ==========")
    print("Total Income:", income)
    print("Total Expenses:", expenses)
    print("Savings:", savings)
    print("Savings Rate:", round(savings_rate, 2), "%")
    print("Average Expense:", round(average, 2))
    print("Highest Expense:", max(expense_list) if expense_list else 0)


# Category-wise Expense Report
def category_report():
    transactions = load_json()

    if transactions is None or not transactions:
        print("No transactions available.")
        return

    df = pd.DataFrame(transactions)

    expenses = df[
        df["transaction_type"] == "Expense"
    ]

    if expenses.empty:
        print("No expense records available.")
        return

    category_totals = expenses.groupby(
        "category"
    )["amount"].sum()

    print("\n======= CATEGORY-WISE EXPENSE REPORT =======")
    print(category_totals.to_string())
    print("Total Expenses:", category_totals.sum())


# Clean Dataset
def clean_dataframe(df):
    required_columns = [
        "transaction_id",
        "transaction_name",
        "transaction_type",
        "category",
        "amount",
        "transaction_date"
    ]

    if not all(column in df.columns for column in required_columns):
        raise ValueError("Dataset does not contain all required columns.")

    df = df[required_columns].copy()

    for column in [
        "transaction_id",
        "transaction_name",
        "transaction_type",
        "category",
        "transaction_date"
    ]:
        df[column] = df[column].astype("string").str.strip()

    df["transaction_name"] = df["transaction_name"].fillna("Unknown")
    df["category"] = df["category"].fillna("Unknown")

    df["amount"] = pd.to_numeric(
        df["amount"], errors="coerce"
    )

    df = df.dropna(subset=["transaction_id", "amount"])

    df = df[
        (df["transaction_id"] != "") &
        (df["amount"] > 0)
    ].copy()

    df["transaction_type"] = (
        df["transaction_type"].str.title()
    )

    df = df[
        df["transaction_type"].isin(["Income", "Expense"])
    ].copy()

    # Accept DD-MM-YYYY and YYYY-MM-DD
    dates = df["transaction_date"]

    parsed_dates = pd.to_datetime(
        dates, format="%d-%m-%Y", errors="coerce"
    )

    missing_dates = parsed_dates.isna()

    parsed_dates.loc[missing_dates] = pd.to_datetime(
        dates.loc[missing_dates],
        format="%Y-%m-%d",
        errors="coerce"
    )

    df["transaction_date"] = parsed_dates
    df = df.dropna(subset=["transaction_date"])

    duplicate_count = df.duplicated(
        subset=["transaction_id"]
    ).sum()

    df = df.drop_duplicates(
        subset=["transaction_id"], keep="last"
    )

    return df, duplicate_count


# NumPy Analysis
def numpy_analysis(df):
    amounts = df["amount"].to_numpy(dtype=float)

    print("\n========== NUMPY ANALYSIS ==========")
    print("Amount Array:", amounts)
    print("Array Shape:", amounts.shape)
    print("Array Data Type:", amounts.dtype)

    if len(amounts) > 0:
        print("Total Amount:", np.sum(amounts))
        print("Average Amount:", np.mean(amounts))
        print("Maximum Amount:", np.max(amounts))
        print("Minimum Amount:", np.min(amounts))

        # Vectorized calculation
        tax_values = amounts * 0.05
        print("5% Calculated Values:", tax_values)


# Analytical Insights
def show_insights(df):
    income = df.loc[
        df["transaction_type"] == "Income", "amount"
    ].sum()

    expenses = df.loc[
        df["transaction_type"] == "Expense", "amount"
    ].sum()

    expense_data = df[
        df["transaction_type"] == "Expense"
    ]

    savings = income - expenses

    print("\n========== ANALYTICAL INSIGHTS ==========")
    print("1. Total Income:", income)
    print("2. Total Expenses:", expenses)
    print("3. Total Savings:", savings)

    if income > 0:
        print(
            "4. Savings Rate:",
            round(savings / income * 100, 2), "%"
        )
    else:
        print("4. Savings Rate: Cannot calculate without income.")

    if not expense_data.empty:
        print(
            "5. Highest Expense:",
            expense_data["amount"].max()
        )

        category_totals = expense_data.groupby(
            "category"
        )["amount"].sum()

        print(
            "6. Highest Spending Category:",
            category_totals.idxmax()
        )

        print(
            "7. Average Expense:",
            expense_data["amount"].mean()
        )
    else:
        print("5. No expense records available.")
        print("6. No spending category available.")
        print("7. Average Expense: 0")


# Prepare Chart-ready DataFrames
# These DataFrames are displayed in memory.
# No additional CSV files are created.
def prepare_chart_data(df):
    data = df.copy()

    data["month"] = data[
        "transaction_date"
    ].dt.strftime("%m-%Y")

    monthly_data = data.groupby(
        ["month", "transaction_type"]
    )["amount"].sum().unstack(fill_value=0)

    for column in ["Income", "Expense"]:
        if column not in monthly_data.columns:
            monthly_data[column] = 0

    monthly_data["Savings"] = (
        monthly_data["Income"] - monthly_data["Expense"]
    )

    monthly_data["Savings Rate"] = np.where(
        monthly_data["Income"] > 0,
        monthly_data["Savings"] / monthly_data["Income"] * 100,
        0
    )

    category_data = data[
        data["transaction_type"] == "Expense"
    ].groupby(
        "category"
    )["amount"].sum().reset_index()

    income_expense_data = monthly_data[
        ["Income", "Expense"]
    ].reset_index()

    savings_data = monthly_data[
        ["Savings", "Savings Rate"]
    ].reset_index()

    trends_data = monthly_data.reset_index()

    print("\n========== CHART-READY DATAFRAMES ==========")

    print("\nMonthly Spending:")
    print(monthly_data)

    print("\nCategory-wise Expenses:")
    print(category_data)

    print("\nSavings Rate:")
    print(savings_data)

    print("\nIncome versus Expenses:")
    print(income_expense_data)

    print("\nSpending Trends:")
    print(trends_data)

    return monthly_data, category_data


# Budget Analysis
def budget_analysis(df):
    print("\n========== BUDGET ANALYSIS ==========")

    budget = get_amount()

    budget_month = input(
        "Enter Month (MM-YYYY): "
    ).strip()

    try:
        datetime.strptime(budget_month, "%m-%Y")
    except ValueError:
        print("Invalid month format.")
        return

    data = df.copy()

    data["month"] = data[
        "transaction_date"
    ].dt.strftime("%m-%Y")

    month_expenses = data[
        (data["month"] == budget_month) &
        (data["transaction_type"] == "Expense")
    ]["amount"].sum()

    remaining = budget - month_expenses

    budget_df = pd.DataFrame({
        "Monthly Budget": [budget],
        "Actual Expenses": [month_expenses],
        "Budget Variance": [remaining]
    })

    print(budget_df.to_string(index=False))

    if remaining >= 0:
        print("You are within your budget!")
    else:
        print("You have exceeded your budget.")


# Performance Comparison
# Target: 100,000 rows where feasible
def performance_comparison(df):
    amounts = df["amount"].to_numpy(dtype=float)

    if len(amounts) == 0:
        print("No data available for performance comparison.")
        return

    repeat_count = (100000 // len(amounts)) + 1
    test_data = np.tile(amounts, repeat_count)[:100000]

    start_time = time.perf_counter()

    python_total = 0

    for amount in test_data:
        python_total += amount

    python_time = time.perf_counter() - start_time

    start_time = time.perf_counter()

    numpy_total = np.sum(test_data)

    numpy_time = time.perf_counter() - start_time

    print("\n====== PERFORMANCE COMPARISON ======")
    print("Number of Test Rows:", len(test_data))
    print("Python Loop Total:", python_total)
    print("NumPy Total:", numpy_total)
    print("Python Loop Time:", python_time)
    print("NumPy Time:", numpy_time)

    print(
        "Results Match:",
        math.isclose(
            python_total, float(numpy_total),
            rel_tol=1e-9
        )
    )


# Common DataFrame Analysis
def analyze_dataframe(df, source_name):
    print("\n========== ORIGINAL", source_name, "DATA ==========")
    print(df.head().to_string(index=False))

    print("\nOriginal Dataset Shape:", df.shape)
    print("Columns:", df.columns.tolist())

    print("\nData Types:")
    print(df.dtypes)

    print("\nMissing Values:")
    print(df.isnull().sum())

    cleaned_df, duplicate_count = clean_dataframe(df)

    print("\n========== CLEANED DATASET ==========")
    print(cleaned_df.to_string(index=False))

    print("\nCleaned Dataset Shape:", cleaned_df.shape)
    print("Duplicate Records Found:", duplicate_count)
    print("Records After Cleaning:", len(cleaned_df))

    if cleaned_df.empty:
        print("No valid records available for analysis.")
        return None

    # GroupBy and Aggregation
    print("\n========== GROUPBY ANALYSIS ==========")

    grouped_data = cleaned_df.groupby(
        "transaction_type"
    ).agg(
        Total_Amount=("amount", "sum"),
        Average_Amount=("amount", "mean"),
        Record_Count=("transaction_id", "count")
    )

    print(grouped_data)

    # Map operation
    cleaned_df["type_code"] = cleaned_df[
        "transaction_type"
    ].map({
        "Income": 1,
        "Expense": -1
    })

    print("\nMapped Transaction Types:")
    print(
        cleaned_df[
            ["transaction_type", "type_code"]
        ].head().to_string(index=False)
    )

    # Apply operation
    cleaned_df["amount_category"] = cleaned_df[
        "amount"
    ].apply(
        lambda amount: "High" if amount >= 10000 else "Normal"
    )

    print("\nAmount Categories:")
    print(
        cleaned_df[
            ["amount", "amount_category"]
        ].head().to_string(index=False)
    )

    prepare_chart_data(cleaned_df)
    numpy_analysis(cleaned_df)
    show_insights(cleaned_df)
    budget_analysis(cleaned_df)
    performance_comparison(cleaned_df)

    return cleaned_df


# Import CSV Records into JSON
def import_csv_to_json():
    if not CSV_FILE.exists():
        print("transactions.csv does not exist.")
        return

    transactions = load_json()

    if transactions is None:
        return

    try:
        df = pd.read_csv(CSV_FILE)

        cleaned_df, duplicate_count = clean_dataframe(df)

        existing_ids = {
            t["transaction_id"] for t in transactions
        }

        imported_count = 0

        for row in cleaned_df.itertuples(index=False):
            transaction_id = str(row.transaction_id)

            if transaction_id not in existing_ids:
                transactions.append({
                    "transaction_id": transaction_id,
                    "transaction_name": str(row.transaction_name),
                    "transaction_type": str(row.transaction_type),
                    "category": str(row.category),
                    "amount": float(row.amount),
                    "transaction_date": row.transaction_date.strftime(
                        "%d-%m-%Y"
                    )
                })

                existing_ids.add(transaction_id)
                imported_count += 1

        print("Duplicate records found in CSV:", duplicate_count)

        if save_json(transactions):
            print("New records imported:", imported_count)

    except (
        OSError,
        ValueError,
        KeyError,
        pd.errors.ParserError,
        pd.errors.EmptyDataError
    ) as error:
        print("CSV import error:", error)


# Verify CSV and JSON Records
def verify_datasets(csv_df, json_df):
    print("\n========== DATASET VERIFICATION ==========")

    csv_cleaned, _ = clean_dataframe(csv_df)
    json_cleaned, _ = clean_dataframe(json_df)

    print("CSV Record Count:", len(csv_cleaned))
    print("JSON Record Count:", len(json_cleaned))

    print(
        "CSV Total Amount:",
        csv_cleaned["amount"].sum()
    )

    print(
        "JSON Total Amount:",
        json_cleaned["amount"].sum()
    )

    # Merge using transaction ID
    merged_df = pd.merge(
        csv_cleaned,
        json_cleaned,
        on="transaction_id",
        how="outer",
        suffixes=("_csv", "_json"),
        indicator=True,
        validate="one_to_one"
    )

    print("\nMerged Dataset Shape:", merged_df.shape)
    print("Merge Status:")
    print(merged_df["_merge"].value_counts())

    matching_counts = (
        len(csv_cleaned) == len(json_cleaned)
    )

    matching_totals = math.isclose(
        float(csv_cleaned["amount"].sum()),
        float(json_cleaned["amount"].sum()),
        rel_tol=1e-9
    )

    matching_ids = (
        set(csv_cleaned["transaction_id"]) ==
        set(json_cleaned["transaction_id"])
    )

    print("Record Counts Match:", matching_counts)
    print("Total Amounts Match:", matching_totals)
    print("Transaction IDs Match:", matching_ids)


# Option 9: CSV Operations Using Pandas
def view_csv():
    print("\n========== CSV OPERATIONS ==========")
    print("1. Export JSON Records to CSV and Analyse")
    print("2. Import CSV Records into JSON")
    print("3. View Existing CSV Dataset")

    choice = input("Enter your choice: ").strip()

    if choice == "1":
        transactions = load_json()

        if transactions is None:
            return

        if not export_csv(transactions):
            return

    elif choice == "2":
        import_csv_to_json()
        return

    elif choice == "3":
        if not CSV_FILE.exists():
            print("CSV file does not exist. Export JSON first.")
            return

    else:
        print("Invalid choice.")
        return

    try:
        csv_df = pd.read_csv(CSV_FILE)

        print("\n========== CSV DATA ==========")
        print(csv_df.to_string(index=False))

        cleaned_df = analyze_dataframe(
            csv_df, "CSV"
        )

        if cleaned_df is None:
            return

        # Verify CSV against JSON
        json_records = load_json()

        if json_records is not None:
            json_df = pd.DataFrame(json_records)

            verify_datasets(
                csv_df,
                json_df
            )

        print("\nCSV analysis completed successfully!")

    except (
        FileNotFoundError,
        ValueError,
        OSError,
        pd.errors.ParserError,
        pd.errors.EmptyDataError
    ) as error:
        print("CSV processing error:", error)


# Option 10: JSON Analysis Using Pandas
def view_json():
    if not JSON_FILE.exists():
        print("JSON file does not exist.")
        return

    try:
        df = pd.read_json(JSON_FILE)

        if df.empty:
            print("No transactions available.")
            return

        cleaned_df = analyze_dataframe(
            df, "JSON"
        )

        if cleaned_df is None:
            return

        print("\nJSON analysis completed successfully!")

    except (
        ValueError,
        OSError,
        pd.errors.ParserError
    ) as error:
        print("JSON processing error:", error)


# Main Menu
while True:
    print("\n========================================")
    print(" SPENDSMART PERSONAL FINANCE ANALYTICS SYSTEM")
    print("========================================")

    print("1. Add Transaction")
    print("2. View All Transactions")
    print("3. Search Transaction by ID")
    print("4. Update Transaction")
    print("5. Delete Transaction")
    print("6. Daily and Monthly Reports")
    print("7. Financial Summary")
    print("8. Category-wise Expense Report")
    print("9. View CSV Dataset using Pandas")
    print("10.View JSON Dataset using Pandas")
    print("11. Exit")

    choice = input("\nEnter your choice: ").strip()

    if choice == "1":
        add_transaction()

    elif choice == "2":
        view_transactions()

    elif choice == "3":
        search_transaction()

    elif choice == "4":
        update_transaction()

    elif choice == "5":
        delete_transaction()

    elif choice == "6":
        financial_reports()

    elif choice == "7":
        financial_summary()

    elif choice == "8":
        category_report()

    elif choice == "9":
        view_csv()

    elif choice == "10":
        view_json()

    elif choice == "11":
        print("Thank you for using SpendSmart!")
        break

    else:
        print("Invalid choice. Please try again.")