# Questions for the oral exam

1. When is stock reserved? The cart reserves nothing. The transaction applies the deduction, and commit makes the completed sale permanent.
2. Why can receipt 73 be missing? An attempted insert can consume an auto-increment value before rollback. Count rows to count orders.
3. Why store the sale price twice? Catalogue price and historical price represent different facts. A price change should leave an old receipt unchanged.
4. What stops overselling? The MySQL checkout requests locks and a nonnegative stock constraint rejects an excessive deduction. The caller rolls back on failure. The concurrent test was performed on SQLite.
5. What do the triggers do? Each inserted line adds a negative movement. Each movement changes the product balance.
6. What does the cart key guarantee? Each customer can have only one cart row per product. Adding it again increments quantity.
7. Why normalize categories? A category name depends on its category ID. Editing one category row updates the label used by every related product.
8. Why store cents? Integer multiplication preserves exact cents in the tested range.
9. Why add ID after time in the index? Two orders can share a timestamp. Using ID breaks the tie deterministically.
10. Why did the wider index help? Entries for one buyer are grouped and ordered by newest time and ID. The engine can stop after ten matches.
11. Why report medians? One unusually slow trial has less influence on the median. The workbook keeps every trial for inspection.
12. Can we claim 0.270 ms website response time? No. That timing covers an isolated server workload including ID aggregation. It omits page rendering and network transfer.
13. What is the main limitation? The dataset is evenly distributed and tests ran in a fixed order during initialization. Repeat with skewed customers and concurrent sessions.
14. What would real payments change? An external payment can succeed even if a database commit fails. A real store needs payment states, unique request references and reconciliation.
15. Which design would you change first? Add a price confirmation step if the reviewed total changes and measure insert overhead before adding more indexes.
