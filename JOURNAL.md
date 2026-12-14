Entry 1 — December 5, 2026 (Milestone 1)
Challenge: Reading lines from transactions.txt without the csv module when there are extra spaces or blank lines at the bottom of the file.
What I Tried & Learned: At first, I just did line.split(",") on each line. That caused an IndexError when it hit an empty line at the end of the file, and the \n at the end of each line caused issues when converting the amount to a float.
Resolution: I used line.strip() first to clean off spaces and newlines, skipped empty lines with if not cleaned: continue, and made sure len(parts) == 4 before making a Transaction object.

Entry 2 — December 6, 2026 (Milestone 1)
Challenge: Stopping the program from crashing if someone types letters instead of a number or types the date wrong when adding a transaction.
What I Tried & Learned: At first, I used float(input()) right away, which crashed the whole program with a ValueError whenever I mistyped an amount. Bad date formats also broke how I got the month number later on.
Resolution: I made two helper functions (prompt_valid_float() and prompt_valid_date()) with while True loops and try/except so the program keeps asking until the input is valid.

Entry 3 — December 7, 2026 (Milestone 2)
Challenge: Getting the category totals and over-budget warnings to work when expenses are stored as negative numbers.
What I Tried & Learned: Originally, I added txn.amount straight into the category dictionary. Since expenses are negative (like -45.00), the total came out negative too, so spent > limit was always false and never showed *** OVER BUDGET ***.
Resolution: I updated the loop to check if txn.amount < 0: and add abs(txn.amount) instead. That kept spending totals positive so the budget limit check worked properly.

Entry 4 — December 8, 2026 (Milestone 2)
Challenge: Setting up the 2D monthly_matrix list without all the rows overwriting each other.
What I Tried & Learned: I first tried monthly_matrix = [[0.0] * 12] * len(categories). When I added an expense to January in one row, it showed up in January for every category because Python copied the same list reference for every row.
Resolution: I switched to using nested for loops to build a separate [0.0] list of 12 items for each row so every category updates on its own.

Entry 5 — December 9, 2026 (Milestone 2)
Challenge: Sorting dates in order before running recursive binary search in find_transaction_by_date().
What I Tried & Learned: When I sorted by the date string directly, "01/15/2026" came before "12/01/2025" because it sorted alphabetically by month instead of by year first, which broke binary search.
Resolution: I wrote a _date_sort_key() helper that splits "MM/DD/YYYY" into (year, month, day) integers. Sorting and searching by that tuple keeps dates in real calendar order.

Entry 6 — December 11, 2026 (Milestone 3)
Challenge: Getting the two pointers in find_refund_matches() to match purchases with refunds without pairing two expenses together.
What I Tried & Learned: After sorting transactions from smallest (most negative) to largest (most positive), my while left < right: loop kept going even after one pointer crossed zero, which tried to pair two positive numbers together.
Resolution: I added if left_txn.amount >= 0 or right_txn.amount <= 0: break so it stops if either pointer leaves its side. When the two amounts add up to 0, both pointers move inward; otherwise, whichever side is further from zero moves inward.