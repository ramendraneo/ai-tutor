"""Story-driven SQL foundations with an objective diagnostic and safe SQLite lab."""
from __future__ import annotations
import json
import sqlite3
from pathlib import Path
from typing import Any

PROGRESS_FILE = Path(__file__).with_name("sql_foundations_progress.json")

DIAGNOSTIC = [
 {"q":"A table named customers has one row per customer. What does that sentence describe?", "opts":["The table's grain", "Its index", "Its sort order", "Its storage format"], "a":0, "why":"Grain tells you what one row represents. If you cannot state the grain, joins and counts are risky."},
 {"q":"You need every customer, including customers who have never made a transaction. Which join fits?", "opts":["INNER JOIN", "LEFT JOIN from customers to transactions", "CROSS JOIN", "SELF JOIN"], "a":1, "why":"LEFT JOIN preserves every row from the left table and fills missing right-side values with NULL."},
 {"q":"Which clause filters individual rows before grouping?", "opts":["HAVING", "ORDER BY", "WHERE", "DISTINCT"], "a":2, "why":"WHERE filters source rows. HAVING filters groups after aggregation."},
 {"q":"Which clause filters groups such as departments with more than 10 people?", "opts":["WHERE COUNT(*) > 10", "HAVING COUNT(*) > 10", "GROUP BY COUNT(*)", "ORDER BY COUNT(*)"], "a":1, "why":"HAVING is evaluated after GROUP BY and can filter aggregate results."},
 {"q":"What does COUNT(*) count?", "opts":["Only non-NULL values in one chosen column", "All rows that survive the WHERE clause", "Only unique rows", "Only numeric values"], "a":1, "why":"COUNT(*) counts rows. COUNT(column) ignores NULL in that column; COUNT(DISTINCT column) counts unique non-NULL values."},
 {"q":"A customer has three transactions. You join customers to transactions and then count customer rows. What can happen?", "opts":["The customer appears three times", "The join automatically deduplicates", "The customer disappears", "SQL rejects the query"], "a":0, "why":"A one-to-many join repeats the parent row. Count at the correct grain or aggregate transactions first."},
 {"q":"Which expression safely returns 'Unknown' when segment is NULL?", "opts":["segment = 'Unknown'", "COALESCE(segment, 'Unknown')", "COUNT(segment)", "NULLIF(segment, 'Unknown')"], "a":1, "why":"COALESCE returns the first non-NULL expression. NULL is not the same as an empty string."},
 {"q":"Which query returns the 5 most recent transactions?", "opts":["SELECT * FROM transactions LIMIT 5", "SELECT * FROM transactions ORDER BY txn_date DESC LIMIT 5", "SELECT TOP 5 * FROM transactions", "SELECT * FROM transactions GROUP BY txn_date"], "a":1, "why":"Without ORDER BY, the database does not promise which five rows are returned. Syntax varies by SQL dialect."},
 {"q":"Why can WHERE YEAR(txn_date) = 2026 be slower than a date range?", "opts":["YEAR is always inaccurate", "Applying a function to the column can prevent an index range seek", "WHERE cannot filter dates", "Indexes only store strings"], "a":1, "why":"A predicate such as txn_date >= '2026-01-01' AND txn_date < '2027-01-01' is generally more index-friendly (SARGable)."},
 {"q":"You need each transaction plus that customer's total spend, without collapsing transaction rows. Which concept fits?", "opts":["GROUP BY only", "Window SUM() OVER (PARTITION BY customer_id)", "DISTINCT", "UNION"], "a":1, "why":"A window aggregate calculates across related rows while retaining each input row."},
 {"q":"Which condition correctly finds missing manager_id values?", "opts":["manager_id = NULL", "manager_id IS NULL", "manager_id == NULL", "manager_id IN NULL"], "a":1, "why":"NULL represents unknown/missing. Use IS NULL or IS NOT NULL, not equality."},
 {"q":"A report shows total transaction amount doubled after joining to a customer-tags table. Most likely cause?", "opts":["SUM is broken", "The join multiplied rows because a customer has multiple tags", "ORDER BY duplicated values", "NULL values became zero"], "a":1, "why":"This is join fan-out. Check table grain and cardinality before aggregating; pre-aggregate or use EXISTS when appropriate."},
]

CHAPTERS = [
 {"id":"case_file","title":"The Missing Million: a bank's first mystery", "scene":"Monday, 8:42 AM. Mira, the analytics lead, walks into the Meridian Bank war room. The CFO says the monthly transaction dashboard is short by ₹1.2 million. The team has a database, but nobody agrees what one row means. Your first job is not to write clever SQL. It is to understand the evidence.", "idea":"SQL is a language for asking questions of relational data. A table is a set of rows and columns; a query describes the rows and columns you want back. Before querying, define the grain: what exactly does one row represent? A customer table may be one row per customer; a transaction table is usually one row per transaction. Those are different grains.", "walk":"Imagine customers: C101 / Asha, C102 / Ravi, C103 / Noor. Transactions: T1 / C101 / ₹500, T2 / C101 / ₹700, T3 / C102 / ₹200. The customer table has 3 rows; the transaction table has 3 rows. Asha appears once in customers but twice in transactions. That is not a duplicate: it is the business relationship.", "sql":"SELECT customer_id, customer_name\nFROM customers\nORDER BY customer_id;", "result":"Returns one row per customer, sorted by customer_id. SELECT chooses columns; FROM chooses the source; ORDER BY controls presentation order.", "challenge":"If you want a transaction-level report, what should one output row represent?", "opts":["One row per customer", "One row per transaction", "One row per branch", "One row per month"], "answer":1, "explain":"The requested report is transaction-level, so the output grain should be one row per transaction. This simple decision prevents many inflated totals later."},
 {"id":"select_filter","title":"The suspect list: SELECT, WHERE and ORDER BY", "scene":"Mira gives you a list of 50,000 transactions and asks for only declined transactions above ₹10,000 from the latest date first. The detective's rule: never retrieve everything if the question asks for a subset.", "idea":"SELECT specifies output columns. FROM identifies the table. WHERE filters individual rows. ORDER BY sorts the final result. LIMIT restricts how many rows are returned (supported by SQLite, PostgreSQL and several other engines; SQL Server commonly uses TOP or OFFSET/FETCH). SQL is declarative: you describe the result, not a step-by-step loop.", "walk":"Read the query like a sentence: 'Show transaction_id, amount and status from transactions where status is Declined and amount exceeds 10,000; sort newest first; show at most 10.' Text values use single quotes. Numeric values do not need quotes. Dates and dialects need care.", "sql":"SELECT transaction_id, amount, status, txn_date\nFROM transactions\nWHERE status = 'Declined'\n  AND amount > 10000\nORDER BY txn_date DESC\nLIMIT 10;", "result":"Only matching rows remain; the newest appear first; no more than 10 rows are returned. Filtering happens before sorting the final result.", "challenge":"Which clause removes rows that do not meet the amount condition?", "opts":["SELECT", "WHERE", "ORDER BY", "LIMIT"], "answer":1, "explain":"WHERE filters rows. SELECT chooses columns, ORDER BY sorts, and LIMIT caps the result size."},
 {"id":"aggregates","title":"Follow the money: COUNT, SUM, AVG and GROUP BY", "scene":"The CFO does not want a list of transactions. She wants total value and transaction count by branch. The raw ledger has thousands of rows; the answer should have one row per branch.", "idea":"Aggregate functions summarise many rows: COUNT(*) counts rows, SUM(amount) totals values, AVG(amount) calculates the mean, MIN/MAX find extremes. GROUP BY defines the output grain of the summary. Every selected expression must be aggregated or included in the grouping key (with some engine-specific functional-dependency rules).", "walk":"If Downtown has three transactions of 100, 200 and 300, SUM is 600, COUNT is 3 and AVG is 200. GROUP BY branch_id creates one summary row for Downtown. Do not confuse number of transactions with number of customers.", "sql":"SELECT branch_id,\n       COUNT(*) AS transaction_count,\n       SUM(amount) AS total_amount,\n       AVG(amount) AS average_amount\nFROM transactions\nGROUP BY branch_id\nORDER BY total_amount DESC;", "result":"One row per branch. The aliases make the output readable. ORDER BY sorts the grouped results by the calculated total.", "challenge":"You need one row per customer with their total spend. What belongs in GROUP BY?", "opts":["transaction_id", "customer_id", "amount", "txn_date"], "answer":1, "explain":"The desired output grain is one row per customer, so group by customer_id. Adding transaction_id would split the customer back into transaction-level rows."},
 {"id":"having_null","title":"The false alibi: HAVING, NULL and CASE", "scene":"A manager claims a branch has no declined transactions because its decline total is blank. Another analyst says the query filtered the wrong thing. You must separate row filters from group filters and understand missing values.", "idea":"WHERE filters rows before aggregation. HAVING filters groups after aggregation. NULL means missing/unknown, so comparisons like = NULL do not work; use IS NULL. COALESCE replaces NULL with a fallback. CASE creates conditional categories and business rules.", "walk":"First remove irrelevant rows with WHERE. Then group. Then use HAVING to keep groups whose aggregate meets a condition. For conditional totals, SUM(CASE WHEN status='Declined' THEN amount ELSE 0 END) is a common portable pattern. Be explicit about whether NULL should count as zero or remain unknown.", "sql":"SELECT branch_id,\n       SUM(CASE WHEN status = 'Declined' THEN amount ELSE 0 END) AS declined_value,\n       COUNT(*) AS txn_count\nFROM transactions\nWHERE txn_date >= '2026-01-01'\nGROUP BY branch_id\nHAVING COUNT(*) >= 2;", "result":"The query filters transaction dates first, calculates a conditional declined total per branch, and then retains branches with at least two transactions.", "challenge":"You want only branches whose total transaction value exceeds ₹1 lakh. Where does that condition go?", "opts":["WHERE SUM(amount) > 100000", "HAVING SUM(amount) > 100000", "ORDER BY SUM(amount) > 100000", "SELECT SUM(amount) > 100000"], "answer":1, "explain":"The condition applies to an aggregate group, so use HAVING. WHERE cannot generally filter an aggregate calculated by the same SELECT."},
 {"id":"joins","title":"The witness reunion: INNER and LEFT JOIN", "scene":"A customer-success report has mysteriously lost customers who never transacted. The original query used an INNER JOIN. The business question says every customer must appear, even if they have no transaction. You have found the bug.", "idea":"JOIN combines rows using a relationship. INNER JOIN keeps matching pairs. LEFT JOIN keeps every row from the left input and attaches matching right rows; unmatched right-side columns become NULL. A one-to-many join repeats the left row once per match. That is normal relational behaviour, but it can inflate sums and counts.", "walk":"A customer with three transactions becomes three joined rows. A customer with zero transactions still appears once with NULL transaction fields in a LEFT JOIN. If you count transaction_id, the no-transaction customer contributes zero; COUNT(*) would count the preserved customer row as one. That distinction matters.", "sql":"SELECT c.customer_id, c.customer_name,\n       COUNT(t.transaction_id) AS txn_count,\n       COALESCE(SUM(t.amount), 0) AS total_spend\nFROM customers AS c\nLEFT JOIN transactions AS t\n  ON c.customer_id = t.customer_id\nGROUP BY c.customer_id, c.customer_name\nORDER BY total_spend DESC;", "result":"Every customer is preserved. Customers without transactions show txn_count=0 and total_spend=0. COUNT(t.transaction_id) ignores NULL values from unmatched rows.", "challenge":"Why is COUNT(t.transaction_id) safer than COUNT(*) for counting transactions after this LEFT JOIN?", "opts":["It is always faster", "It counts only matched transaction IDs, not the preserved customer row", "COUNT(*) is invalid after joins", "It removes duplicate customers automatically"], "answer":1, "explain":"For a customer with no transaction, the LEFT JOIN still emits one row. COUNT(*) would count that row; COUNT(transaction_id) ignores its NULL transaction_id."},
 {"id":"subqueries_cte","title":"The case board: subqueries and CTEs", "scene":"The risk director wants a list of customers whose total spend is above the bank-wide average customer spend. You need a query that reads like a clear investigation, not a tangled paragraph.", "idea":"A subquery is a query nested inside another query. A CTE (Common Table Expression) gives a named temporary result using WITH. CTEs improve readability and help separate stages; they are not automatically faster than subqueries, and optimizer behaviour depends on the database.", "walk":"Stage 1: calculate spend per customer. Stage 2: calculate the average of those customer totals. Stage 3: compare each customer total to that average. Notice the grain at each stage: transaction → customer → one overall average.", "sql":"WITH customer_spend AS (\n  SELECT customer_id, SUM(amount) AS total_spend\n  FROM transactions\n  GROUP BY customer_id\n),\nbank_average AS (\n  SELECT AVG(total_spend) AS avg_spend\n  FROM customer_spend\n)\nSELECT cs.customer_id, cs.total_spend\nFROM customer_spend AS cs\nCROSS JOIN bank_average AS ba\nWHERE cs.total_spend > ba.avg_spend;", "result":"The first CTE produces one row per customer. The second produces one row for the bank-wide average. CROSS JOIN attaches that single value to each customer row for comparison.", "challenge":"What is the main benefit of a well-named CTE in a multi-step analytical query?", "opts":["It guarantees parallel execution", "It makes logical stages easier to read, test and reason about", "It automatically creates an index", "It removes NULLs"], "answer":1, "explain":"A CTE is a readability and composition tool. It does not by itself guarantee materialization, an index or better performance."},
 {"id":"window","title":"Keep every row: window functions", "scene":"The fraud team asks for each transaction plus the customer's lifetime total and the previous transaction date. GROUP BY would collapse the ledger. You need an analytical lens that keeps every transaction visible.", "idea":"Window functions calculate across a related set of rows while preserving the current row. OVER defines the window. PARTITION BY creates independent groups; ORDER BY establishes sequence. SUM(...) OVER gives a running or partition total; LAG/LEAD look at neighbouring rows; ROW_NUMBER ranks rows within a partition.", "walk":"For each customer, sort transactions by date. LAG(txn_date) gives the previous transaction date. SUM(amount) OVER (PARTITION BY customer_id) repeats the customer's total on each of their transaction rows. Add an ordered frame when you need a running total, and specify deterministic tie-breakers.", "sql":"SELECT transaction_id, customer_id, txn_date, amount,\n       SUM(amount) OVER (PARTITION BY customer_id) AS customer_total,\n       LAG(txn_date) OVER (PARTITION BY customer_id ORDER BY txn_date, transaction_id) AS previous_txn_date\nFROM transactions\nORDER BY customer_id, txn_date, transaction_id;", "result":"Every transaction remains in the output. The customer total repeats across that customer's rows; the first transaction has no previous date, so LAG returns NULL.", "challenge":"Which window clause makes each customer's calculation independent from other customers?", "opts":["ORDER BY", "PARTITION BY customer_id", "LIMIT", "HAVING"], "answer":1, "explain":"PARTITION BY divides the rows into customer-specific windows without collapsing them."},
 {"id":"production","title":"The production review: correctness, performance and trust", "scene":"The dashboard is fixed, but the platform engineer asks whether the query is safe to run every morning on a 900-million-row ledger. A correct answer that takes hours is not a production answer. You are now reviewing like a lead consultant.", "idea":"Start with correctness: define grain, join cardinality, NULL policy, date boundaries and duplicate handling. Then inspect performance: select only needed columns, filter early, avoid wrapping indexed columns in functions where possible, check join keys and data types, inspect EXPLAIN/EXPLAIN ANALYZE in the target engine, and measure rather than guess. SQL dialects differ—validate syntax in the actual warehouse.", "walk":"For calendar year 2026, prefer a half-open range: txn_date >= '2026-01-01' AND txn_date < '2027-01-01'. This handles timestamps on the final day and can be more index-friendly than applying YEAR() to the column. Always check the query plan and actual row counts.", "sql":"SELECT customer_id, SUM(amount) AS total_spend\nFROM transactions\nWHERE txn_date >= '2026-01-01'\n  AND txn_date <  '2027-01-01'\nGROUP BY customer_id;", "result":"A clear date range makes the time boundary explicit. In production, compare estimated and actual rows, inspect scans/shuffles/spills and test against representative volumes.", "challenge":"What is the first thing to check when a join unexpectedly doubles a metric?", "opts":["Add DISTINCT immediately", "Check the grain and cardinality on both sides of the join", "Increase the warehouse size", "Remove the GROUP BY"], "answer":1, "explain":"DISTINCT can hide symptoms and discard legitimate rows. First establish row grain and relationship cardinality; then correct the data model or query."},
]


def _db() -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    con.executescript("""
    CREATE TABLE customers(customer_id TEXT PRIMARY KEY, customer_name TEXT, segment TEXT, home_branch TEXT);
    CREATE TABLE transactions(transaction_id TEXT PRIMARY KEY, customer_id TEXT, txn_date TEXT, amount REAL, status TEXT, channel TEXT);
    INSERT INTO customers VALUES
    ('C101','Asha','Premium','Bengaluru'),('C102','Ravi','Mass','Mysuru'),('C103','Noor','Premium','Bengaluru'),('C104','Dev','Mass','Mangaluru'),('C105','Ira',NULL,'Mysuru');
    INSERT INTO transactions VALUES
    ('T001','C101','2026-01-03',5000,'Settled','UPI'),('T002','C101','2026-01-10',12000,'Declined','Card'),('T003','C101','2026-02-02',7500,'Settled','UPI'),
    ('T004','C102','2026-01-05',2000,'Settled','Card'),('T005','C102','2026-02-11',18000,'Settled','UPI'),('T006','C103','2026-01-12',25000,'Settled','Card'),
    ('T007','C103','2026-02-14',9000,'Declined','UPI'),('T008','C104','2026-02-15',3500,'Settled','NetBanking');
    """)
    return con


def run_query(sql: str) -> tuple[list[str], list[tuple[Any, ...]]]:
    if not isinstance(sql, str):
        raise ValueError("SQL must be text.")
    cleaned = sql.strip()
    if not cleaned:
        raise ValueError("Write a SELECT query first.")
    if len(cleaned) > 10000:
        raise ValueError("Keep the practice query under 10,000 characters.")
    if ";" in cleaned.rstrip(";"):
        raise ValueError("Run one statement at a time.")
    if not cleaned.lower().lstrip().startswith(("select", "with")):
        raise ValueError("For safety, this lab accepts read-only SELECT queries (including WITH ... SELECT) only.")
    con = _db()
    try:
        con.execute("PRAGMA query_only = ON")
        con.set_progress_handler(lambda: 1, 250000)
        cur = con.execute(cleaned)
        if cur.description is None:
            raise ValueError("The SQL lab only returns read-only queries with result columns.")
        return [d[0] for d in cur.description or []], [tuple(row) for row in cur.fetchmany(200)]
    except sqlite3.Error as exc:
        if isinstance(exc, sqlite3.OperationalError) and str(exc) == "interrupted":
            raise ValueError("The query exceeded the SQL lab's execution limit.") from exc
        raise ValueError(f"SQLite says: {exc}") from exc
    finally:
        con.close()


def default_progress() -> dict[str, Any]:
    return {"diagnostic_score": None, "diagnostic_answers": {}, "completed": [], "quiz_answers": {}, "notes": {}}


def _validate_progress(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("SQL Foundations progress must be an object.")
    defaults = default_progress()
    if not set(data).issubset(defaults):
        raise ValueError("SQL Foundations progress contains unsupported fields.")

    result = defaults.copy()
    result.update(data)
    chapter_ids = {chapter["id"] for chapter in CHAPTERS}
    answers = result["diagnostic_answers"]
    completed = result["completed"]
    quiz_answers = result["quiz_answers"]
    notes = result["notes"]
    score = result["diagnostic_score"]
    if (
        (score is not None and (type(score) is not int or not 0 <= score <= len(DIAGNOSTIC)))
        or not isinstance(answers, dict)
        or not all(
            isinstance(key, str)
            and key.isdigit()
            and str(int(key)) == key
            and 0 <= int(key) < len(DIAGNOSTIC)
            and type(value) is int
            and 0 <= value < len(DIAGNOSTIC[int(key)]["opts"])
            for key, value in answers.items()
        )
        or (
            score is not None
            and (
                set(answers) != {str(index) for index in range(len(DIAGNOSTIC))}
                or sum(
                    answers[str(index)] == question["a"]
                    for index, question in enumerate(DIAGNOSTIC)
                )
                != score
            )
        )
        or not isinstance(completed, list)
        or not all(isinstance(item, str) and item in chapter_ids for item in completed)
        or len(completed) != len(set(completed))
        or not isinstance(quiz_answers, dict)
        or not all(
            isinstance(chapter_id, str)
            and chapter_id in chapter_ids
            and type(correct) is bool
            for chapter_id, correct in quiz_answers.items()
        )
        or not isinstance(notes, dict)
        or not all(
            isinstance(chapter_id, str)
            and chapter_id in chapter_ids
            and isinstance(note, str)
            and len(note) <= 10000
            for chapter_id, note in notes.items()
        )
        or not all(
            result["quiz_answers"].get(chapter_id) is True
            and isinstance(result["notes"].get(chapter_id), str)
            and len(result["notes"][chapter_id].strip()) >= 40
            for chapter_id in completed
        )
    ):
        raise ValueError("SQL Foundations progress contains invalid values or references.")
    return result


def load_progress(path: Path | str = PROGRESS_FILE) -> dict[str, Any]:
    path = Path(path)
    if not path.exists():
        return default_progress()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(
            "SQL Foundations progress is unreadable; back it up before repair."
        ) from exc
    return _validate_progress(data)


def save_progress(
    data: dict[str, Any], path: Path | str = PROGRESS_FILE
) -> None:
    data = _validate_progress(data)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    temporary_path.replace(path)
