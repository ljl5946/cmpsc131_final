"""
FinTrack — Personal Budget & Expense Tracker
CMPSC 131 Final Project — Starter Code

Fill in the TODOs. Do not import the csv module — parse lines yourself
with string methods, per the spec.
"""

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


class Transaction:
    """Represents a single financial transaction."""

    def __init__(self, date: str, description: str, category: str, amount: float):
        self.date = date              # MM/DD/YYYY
        self.description = description
        self.category = category
        self.amount = amount          # negative = expense, positive = income/refund

    def to_line(self) -> str:
        """Format the transaction as a comma-separated line for file export/saving."""
        return f"{self.date},{self.description},{self.category},{self.amount:.2f}"

    def __str__(self) -> str:
        return f"{self.date:<12} | {self.category:<15} | {self.description:<25} | ${self.amount:>9.2f}"


def categorize_amount(amount: float) -> str:
    """Return whether an amount is an Expense or Income/Refund."""
    if amount < 0:
        return "Expense"
    return "Income/Refund"


def is_over_budget(spent: float, limit: float) -> bool:
    """Return True if total spending exceeds the monthly budget limit."""
    return spent > limit


def _date_sort_key(date_str: str) -> tuple:
    """Convert 'MM/DD/YYYY' into (YYYY, MM, DD) integers for chronological sorting."""
    parts = date_str.split("/")
    return (int(parts[2]), int(parts[0]), int(parts[1]))


class BudgetTracker:
    """Holds all transactions and budget limits, and performs analysis."""

    def __init__(self):
        self.transactions = []      # list of Transaction objects
        self.budget_limits = {}     # category (str) -> monthly limit (float)

    # ---------- Loading data ----------

    def load_from_file(self, filename: str) -> None:
        """Parse a comma-separated transaction file into Transaction objects."""
        with open(filename, "r", encoding="utf-8") as file:
            for line in file:
                cleaned = line.strip()
                if not cleaned:
                    continue
                parts = cleaned.split(",")
                if len(parts) != 4:
                    continue
                date = parts[0].strip()
                description = parts[1].strip()
                category = parts[2].strip()
                amount = float(parts[3].strip())
                self.transactions.append(Transaction(date, description, category, amount))

    def add_transaction(self, date: str, description: str, category: str, amount: float) -> None:
        """Create and store a new Transaction."""
        self.transactions.append(Transaction(date, description, category, amount))

    def set_budget_limit(self, category: str, limit: float) -> None:
        """Set or update the monthly spending limit for a category."""
        self.budget_limits[category] = limit

    # ---------- Category summary (dictionaries) ----------

    def get_category_totals(self) -> dict:
        """Return a dictionary mapping each category to total money spent (positive magnitude)."""
        category_totals = {}
        for txn in self.transactions:
            if txn.category not in category_totals:
                category_totals[txn.category] = 0.0
            # Expenses are negative; add their absolute value to total spent
            if txn.amount < 0:
                category_totals[txn.category] += abs(txn.amount)
        return category_totals

    def format_category_summary(self) -> str:
        """Build a formatted string summarizing spending per category and budget flags."""
        totals = self.get_category_totals()
        if not totals:
            return "No transactions loaded."

        lines = []
        header = f"{'Category':<18} | {'Total Spent':>12} | {'Budget Limit':>12} | Status"
        lines.append(header)
        lines.append("-" * len(header))

        for category in sorted(totals.keys()):
            spent = totals[category]
            if category in self.budget_limits:
                limit = self.budget_limits[category]
                limit_str = f"${limit:>11.2f}"
                status = "*** OVER BUDGET ***" if is_over_budget(spent, limit) else "Within Budget"
            else:
                limit_str = "Not Set"
                status = "-"
            lines.append(f"{category:<18} | ${spent:>11.2f} | {limit_str:>12} | {status}")

        return "\n".join(lines)

    # ---------- Monthly spending matrix (2D lists) ----------

    def build_monthly_matrix(self) -> tuple:
        """
        Build a 2D list where rows = sorted unique categories and columns = months 1..12.
        Returns (categories_list, matrix_2d).
        """
        categories = sorted(list({txn.category for txn in self.transactions}))
        # Initialize 2D list: len(categories) rows x 12 columns
        monthly_matrix = []
        for _ in range(len(categories)):
            row = []
            for _ in range(12):
                row.append(0.0)
            monthly_matrix.append(row)

        for txn in self.transactions:
            if txn.amount < 0:
                row_idx = categories.index(txn.category)
                month_idx = int(txn.date.split("/")[0]) - 1
                if 0 <= month_idx < 12:
                    monthly_matrix[row_idx][month_idx] += abs(txn.amount)

        return categories, monthly_matrix

    def format_monthly_matrix(self) -> str:
        """Format the 2D monthly spending matrix as an aligned table."""
        categories, matrix = self.build_monthly_matrix()
        if not categories:
            return "No transactions available for monthly matrix."

        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        header = f"{'Category':<16} | " + " | ".join(f"{m:>7}" for m in months)
        lines = [header, "-" * len(header)]

        for r in range(len(categories)):
            row_vals = " | ".join(f"{matrix[r][c]:>7.2f}" for c in range(12))
            lines.append(f"{categories[r]:<16} | {row_vals}")

        return "\n".join(lines)

    # ---------- Two-pointer refund matching ----------

    def find_refund_matches(self, tolerance: float = 0.01) -> list:
        """
        Sort transactions by amount, then use left/right pointers to find
        purchase (negative) and refund (positive) pairs summing to ~0.
        """
        if len(self.transactions) < 2:
            return []

        sorted_txns = sorted(self.transactions, key=lambda t: t.amount)
        left = 0
        right = len(sorted_txns) - 1
        matches = []

        while left < right:
            left_txn = sorted_txns[left]
            right_txn = sorted_txns[right]

            # We only pair expenses (< 0) with refunds/credits (> 0)
            if left_txn.amount >= 0 or right_txn.amount <= 0:
                break

            pair_sum = left_txn.amount + right_txn.amount
            if abs(pair_sum) <= tolerance:
                matches.append((left_txn, right_txn))
                left += 1
                right -= 1
            elif pair_sum < 0:
                # Expense is larger in magnitude than refund; move left pointer toward 0
                left += 1
            else:
                # Refund is larger in magnitude than expense; move right pointer toward 0
                right -= 1

        return matches

    # ---------- Recursive binary search by date ----------

    def _recursive_binary_search(self, sorted_txns: list, target_key: tuple, low: int, high: int) -> int:
        """Recursive binary search returning an index matching target_key, or -1 if not found."""
        if low > high:
            return -1

        mid = (low + high) // 2
        mid_key = _date_sort_key(sorted_txns[mid].date)

        if mid_key == target_key:
            return mid
        elif mid_key < target_key:
            return self._recursive_binary_search(sorted_txns, target_key, mid + 1, high)
        else:
            return self._recursive_binary_search(sorted_txns, target_key, low, mid - 1)

    def find_transaction_by_date(self, target_date: str) -> list:
        """Sort transactions by date and use recursive binary search to find all matches on target_date."""
        if not self.transactions:
            return []

        sorted_txns = sorted(self.transactions, key=lambda t: _date_sort_key(t.date))
        target_key = _date_sort_key(target_date)

        found_idx = self._recursive_binary_search(sorted_txns, target_key, 0, len(sorted_txns) - 1)
        if found_idx == -1:
            return []

        # Collect adjacent transactions that share the exact same date
        results = [sorted_txns[found_idx]]
        i = found_idx - 1
        while i >= 0 and _date_sort_key(sorted_txns[i].date) == target_key:
            results.insert(0, sorted_txns[i])
            i -= 1

        j = found_idx + 1
        while j < len(sorted_txns) and _date_sort_key(sorted_txns[j].date) == target_key:
            results.append(sorted_txns[j])
            j += 1

        return results

    # ---------- File export & session persistence ----------

    def export_report(self, filename: str) -> None:
        """Write a formatted text report with the category summary and monthly matrix."""
        with open(filename, "w", encoding="utf-8") as file:
            file.write("=== FINTRACK SPENDING REPORT ===\n\n")
            file.write("--- Category Summary ---\n")
            file.write(self.format_category_summary() + "\n\n")
            file.write("--- Monthly Spending Matrix ---\n")
            file.write(self.format_monthly_matrix() + "\n")

    def save_session(self, filename: str) -> None:
        """Save all budget limits and transactions to a plain-text session file."""
        with open(filename, "w", encoding="utf-8") as file:
            for category, limit in self.budget_limits.items():
                file.write(f"LIMIT|{category}|{limit:.2f}\n")
            for txn in self.transactions:
                file.write(f"TXN|{txn.to_line()}\n")

    def load_session(self, filename: str) -> None:
        """Restore budget limits and transactions from a saved session file."""
        self.transactions = []
        self.budget_limits = {}
        with open(filename, "r", encoding="utf-8") as file:
            for line in file:
                cleaned = line.strip()
                if not cleaned:
                    continue
                if cleaned.startswith("LIMIT|"):
                    _, category, limit_str = cleaned.split("|")
                    self.budget_limits[category] = float(limit_str)
                elif cleaned.startswith("TXN|"):
                    _, txn_data = cleaned.split("|", 1)
                    date, desc, cat, amt_str = txn_data.split(",")
                    self.transactions.append(Transaction(date, desc, cat, float(amt_str)))


# ---------- Input Helpers & Menu Loop ----------

def prompt_valid_float(prompt_text: str) -> float:
    """Indefinitely re-prompt the user until a valid floating-point number is entered."""
    while True:
        raw = input(prompt_text).strip()
        try:
            return float(raw)
        except ValueError:
            print("Invalid number. Please enter a valid numeric value (e.g., -45.50 or 120.00).")


def prompt_valid_date(prompt_text: str) -> str:
    """Indefinitely re-prompt until the user enters a date in MM/DD/YYYY format."""
    while True:
        raw = input(prompt_text).strip()
        parts = raw.split("/")
        if len(parts) == 3 and len(parts[0]) == 2 and len(parts[1]) == 2 and len(parts[2]) == 4:
            if parts[0].isdigit() and parts[1].isdigit() and parts[2].isdigit():
                month = int(parts[0])
                day = int(parts[1])
                if 1 <= month <= 12 and 1 <= day <= 31:
                    return raw
        print("Invalid date format. Please use MM/DD/YYYY (e.g., 03/15/2026).")


def main() -> None:
    tracker = BudgetTracker()

    while True:
        print("\n================ FinTrack Menu ================")
        print("1. Load transactions from file")
        print("2. View all transactions")
        print("3. Add a new transaction")
        print("4. Category summary (with over-budget flags)")
        print("5. Monthly spending matrix")
        print("6. Set a budget limit")
        print("7. Find refund/purchase matches (two-pointer)")
        print("8. Search for a transaction by date (recursion)")
        print("9. Export report to file")
        print("10. Save session")
        print("11. Load session")
        print("12. Quit")
        print("===============================================")

        choice = input("Select an option (1-12): ").strip()

        if choice == "1":
            filename = input("Enter filename (default: transactions.txt): ").strip() or "transactions.txt"
            try:
                tracker.load_from_file(filename)
                print(f"Loaded transactions from '{filename}'. Total records: {len(tracker.transactions)}")
            except FileNotFoundError:
                print(f"Error: File '{filename}' not found.")

        elif choice == "2":
            if not tracker.transactions:
                print("No transactions to display.")
            else:
                print(f"\n{'Date':<12} | {'Category':<15} | {'Description':<25} | {'Amount':>10} | Type")
                print("-" * 82)
                for txn in tracker.transactions:
                    print(f"{txn} | {categorize_amount(txn.amount)}")

        elif choice == "3":
            date = prompt_valid_date("Enter date (MM/DD/YYYY): ")
            description = input("Enter description: ").strip()
            category = input("Enter category: ").strip()
            amount = prompt_valid_float("Enter amount (negative for expense, positive for income/refund): ")
            tracker.add_transaction(date, description, category, amount)
            print("Transaction added successfully.")

        elif choice == "4":
            print("\n" + tracker.format_category_summary())

        elif choice == "5":
            print("\n" + tracker.format_monthly_matrix())

        elif choice == "6":
            category = input("Enter category name: ").strip()
            limit = prompt_valid_float(f"Enter monthly budget limit for '{category}': ")
            tracker.set_budget_limit(category, limit)
            print(f"Budget limit for '{category}' set to ${limit:.2f}.")

        elif choice == "7":
            matches = tracker.find_refund_matches()
            if not matches:
                print("No matching purchase/refund pairs found.")
            else:
                print("\nLikely Purchase / Refund Pairs:")
                for purchase, refund in matches:
                    print(f"  Purchase: {purchase}")
                    print(f"  Refund:   {refund}\n")

        elif choice == "8":
            target_date = prompt_valid_date("Enter date to search (MM/DD/YYYY): ")
            found = tracker.find_transaction_by_date(target_date)
            if not found:
                print(f"No transactions found on {target_date}.")
            else:
                print(f"\nTransactions on {target_date}:")
                for txn in found:
                    print(f"  {txn}")

        elif choice == "9":
            filename = input("Enter report output filename (default: report.txt): ").strip() or "report.txt"
            tracker.export_report(filename)
            print(f"Report exported to '{filename}'.")

        elif choice == "10":
            filename = input("Enter session save filename (default: session.txt): ").strip() or "session.txt"
            tracker.save_session(filename)
            print(f"Session saved to '{filename}'.")

        elif choice == "11":
            filename = input("Enter session filename to load (default: session.txt): ").strip() or "session.txt"
            try:
                tracker.load_session(filename)
                print(f"Session loaded from '{filename}'.")
            except FileNotFoundError:
                print(f"Error: Session file '{filename}' not found.")

        elif choice == "12":
            print("Exiting FinTrack. Goodbye!")
            break

        else:
            print("Invalid menu choice. Please enter a number between 1 and 12.")


if __name__ == "__main__":
    main()