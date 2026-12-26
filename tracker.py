import json
import os
from datetime import datetime


class Expense:
    """Represents a single expense record."""

    def __init__(self, amount: float, category: str, description: str, date: str = None):
        self.amount = round(float(amount), 2)
        self.category = category.strip().title()
        self.description = description.strip()
        self.date = date if date else datetime.now().strftime("%Y-%m-%d %H:%M")

    def to_dict(self) -> dict:
        return {
            "amount": self.amount,
            "category": self.category,
            "description": self.description,
            "date": self.date,
        }

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            amount=data["amount"],
            category=data["category"],
            description=data["description"],
            date=data["date"],
        )


class ExpenseManager:
    """Manages expense operations, analytics, and JSON storage."""

    def __init__(self, filename: str = "expenses.json"):
        self.filename = filename
        self.expenses: list[Expense] = []
        self.load_expenses()

    def load_expenses(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as file:
                    data = json.load(file)
                    self.expenses = [Expense.from_dict(item) for item in data]
            except (json.JSONDecodeError, KeyError):
                self.expenses = []

    def save_expenses(self):
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump([exp.to_dict() for exp in self.expenses], file, indent=4)

    def add_expense(self, amount: float, category: str, description: str):
        expense = Expense(amount, category, description)
        self.expenses.append(expense)
        self.save_expenses()
        print(f"\n[Saved] ₹{expense.amount:.2f} under '{expense.category}'.")

    def view_all(self):
        if not self.expenses:
            print("\nNo expenses recorded yet.")
            return

        print("\n" + "=" * 65)
        print(f"{'ID':<4} {'Date':<18} {'Category':<15} {'Amount (₹)':<12} {'Note'}")
        print("-" * 65)
        for idx, exp in enumerate(self.expenses, start=1):
            print(f"{idx:<4} {exp.date:<18} {exp.category:<15} {exp.amount:<12.2f} {exp.description}")
        print("=" * 65)

    def delete_expense(self, index: int):
        if 1 <= index <= len(self.expenses):
            removed = self.expenses.pop(index - 1)
            self.save_expenses()
            print(f"\n[Deleted] '{removed.description}' (₹{removed.amount:.2f}).")
        else:
            print("\n[Error] Invalid expense ID.")

    def category_summary(self):
        if not self.expenses:
            print("\nNo data available for summary.")
            return

        totals = {}
        for exp in self.expenses:
            totals[exp.category] = totals.get(exp.category, 0) + exp.amount

        grand_total = sum(totals.values())
        print("\n--- Spending Breakdown by Category ---")
        for category, total in sorted(totals.items(), key=lambda x: x[1], reverse=True):
            percent = (total / grand_total) * 100
            print(f"{category:<15}: ₹{total:>8.2f} ({percent:.1f}%)")
        print("-" * 38)
        print(f"{'Total Spent':<15}: ₹{grand_total:>8.2f}")


def main():
    manager = ExpenseManager()

    while True:
        print("\n=== Personal Expense Tracker ===")
        print("1. Add Expense")
        print("2. View All Expenses")
        print("3. Category-Wise Summary")
        print("4. Delete an Expense")
        print("5. Exit")

        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            try:
                amount = float(input("Enter amount (₹): "))
                if amount <= 0:
                    print("[Error] Amount must be greater than zero.")
                    continue
                category = input("Enter category (Food, Travel, Books, Bills, etc.): ")
                description = input("Enter short description: ")
                manager.add_expense(amount, category, description)
            except ValueError:
                print("[Error] Please enter a valid number for amount.")

        elif choice == "2":
            manager.view_all()

        elif choice == "3":
            manager.category_summary()

        elif choice == "4":
            manager.view_all()
            if manager.expenses:
                try:
                    idx = int(input("Enter ID to delete: "))
                    manager.delete_expense(idx)
                except ValueError:
                    print("[Error] Enter a valid numeric ID.")

        elif choice == "5":
            print("Exiting Expense Tracker. Data saved to expenses.json.")
            break
        else:
            print("[Error] Invalid choice. Select 1 to 5.")


if __name__ == "__main__":
    main()