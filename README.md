# Counter | Start here

The course database is Counter.sql. It creates a fresh MySQL database called counter. The SQLite file is a separate demonstration copy. Changes do not sync. All data and payments are fictional. Keep this classroom app on localhost.

## Windows setup

Extract the whole ZIP. Open PowerShell inside the Counter folder. Use Python 3.12 with SQLite 3.37 or later. Install dependencies in a local environment.

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

## MySQL 8.4 course version

1. Connect to a local MySQL service in Workbench. Use an empty instance with no database named counter. Open Counter.sql and run the entire script once using an account allowed to create databases, views, triggers and routines. Stop on any error. Existing databases should be preserved.
2. Open queries.sql. Run the queries individually. Expect six products and 72 orders before any edits. Checks 16–19 should return no rows.
3. In the same PowerShell window set the connection details. Use an existing local database account with SELECT, INSERT, UPDATE and DELETE on counter. Replace the username below with that account. This is separate from the two shop logins.

    $env:COUNTER_USER = 'your_mysql_username'
    $env:COUNTER_PASSWORD = (Get-Credential -UserName $env:COUNTER_USER -Message 'Local MySQL login').GetNetworkCredential().Password
    .\.venv\Scripts\python.exe mysql_check.py
    .\.venv\Scripts\python.exe app.py

Open http://127.0.0.1:5050 in a browser. The default MySQL port is 3306. Set COUNTER_PORT if needed. Stop with Ctrl+C. Close the terminal to clear the process environment.

## Quick local demonstration

Open a new terminal without COUNTER_USER set. From the same folder run these commands.

    .\.venv\Scripts\python.exe verify.py
    .\.venv\Scripts\python.exe web_test.py
    .\.venv\Scripts\python.exe app.py

Use the same web address. The two tests use disposable SQLite files. The app uses counter.db. Use a fresh extracted copy to repeat the demo.

## Four-minute demonstration

1. Sign in as manager with Desk-demo-1. Show weekly planners at $444 and 70 notebooks in stock. Sign out.
2. Sign in as shopper with Desk-demo-2. Add the grid notebook twice. Decline the simulated payment. The $29 basket should remain.
3. Simulate a successful payment. Show the new order and 68 notebooks. Explain why the cart is now empty.
4. Open the workbook and compare the smallest and largest datasets. Explain why an index ordered by customer first is less suitable for the manager's store-wide history.

## SQL experiments

Use a separate fresh installation for checkout_example.sql. It changes data and assumes the initial prices and an empty cart. The test hardcodes two notebooks to isolate the transaction. The web application reads quantities from the basket instead.

Run benchmark_mysql.sql once in a fresh counter schema. It creates digits, sample_orders and results and rebuilds only sample_orders as sizes increase. Allow disk space for a million rows. Run all statements in one session. The final table contains 168 observations. The original mysql.tsv is tab-separated with no header. Columns are order count, index, zero-based trial, elapsed microseconds and returned IDs. Use trials 3–13 inclusive. Client round trips can affect times on a running service.

The independent SQLite benchmark uses bench.py. Run it in a copy of this folder because it replaces timings.csv and plans.txt. The two database timers cover different operations.

## What was verified

MySQL 8.4.13 ran Counter.sql, the two checkout transactions and the benchmark through an initialization file. A normal server socket was unavailable during development. Run mysql_check.py and the four-minute demonstration locally to check the live connection. The two-buyer test, Flask route checks and rendered application views used SQLite. The PNG views use print styling. No real payment service is connected.

## Submission

Fill in the school, name, ID and submission date in Report.docx, plus the name on the abstract page and first slide. Confirm the tutor and major. Export the edited report as PDF and check the contents page. Review the AI disclosure against the course rules. Submit the MySQL file with the report.

