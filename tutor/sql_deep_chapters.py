"""Deep, story-led SQL chapters for Meridian Technical Library (4-5/5 depth)."""
from __future__ import annotations

from typing import Any

SQL_DEEP_CHAPTERS: list[dict[str, Any]] = [
    {
        "id": "sql-lag",
        "title": "The Rear-View Mirror: Mastering LAG() Without Calendar Traps",
        "level": "Deep Dive · SQL Window Functions",
        "story": (
            "09:10 AM on the Meridian Relay. Mira Sen's fraud alert dashboard flags Customer `C-409` for a "
            "'suspicious 2x jump in daily spend.' When Dev checks the raw ledger, `C-409` spent ₹5,000 on Monday, "
            "nothing on Tuesday–Thursday, and ₹10,000 on Friday. The query used `LAG(amount)` and labelled the "
            "result `yesterday_amount`. Sera Voss shakes her head: 'LAG looks at the previous *row*, not yesterday's *date*. "
            "If you don't know the difference, your fraud alerts will lie to compliance.'"
        ),
        "lesson": (
            "**What `LAG()` actually does:**\n"
            "`LAG(expr, offset, default)` reaches backward `offset` **physical rows** inside the current partition "
            "and returns `expr` from that earlier row—**without collapsing the table** like `GROUP BY`.\n\n"
            "**Full Signature & Mechanics:**\n"
            "```sql\n"
            "LAG(value_expr [, offset [, default_value]])\n"
            "OVER (\n"
            "  [PARTITION BY partition_cols]\n"
            "  ORDER BY sort_cols [ASC|DESC] [NULLS FIRST|LAST]\n"
            ")\n"
            "```\n"
            "- **`offset` (default `1`):** Must be a non-negative integer (`0` returns current row, `2` looks 2 rows back).\n"
            "- **`default_value` (default `NULL`):** Returned **ONLY when the target row does not exist** (e.g., row #1 of a partition). "
            "**Crucial trap:** if the previous row *exists* and its column value is `NULL`, `LAG()` returns **`NULL`**, NOT `default_value`!\n"
            "- **Deterministic `ORDER BY`:** If two transactions share the exact same `txn_ts`, the engine can swap their order between runs. "
            "Always append a unique tie-breaker key like `ORDER BY txn_ts, transaction_id`.\n"
            "- **Positional vs. Calendar Arithmetic:** `LAG()` has zero awareness of calendar gaps. If a customer skips 12 days, `LAG()` still "
            "returns the event from 12 days ago. When you genuinely need *yesterday* (`date - 1 day`), either join to a **date spine** first "
            "or use a `RANGE BETWEEN INTERVAL '1' DAY PRECEDING` window where supported."
        ),
        "trace_table": (
            "| row_num | customer_id | txn_date   | amount | LAG(amount, 1, 0) | delta (amount - prev) | Notes |\n"
            "|--------:|-------------|------------|-------:|------------------:|----------------------:|-------|\n"
            "| 1 | C-409 | 2026-12-01 | 5,000 | 0 | +5,000 | Row #1 has no prior row -> default `0` |\n"
            "| 2 | C-409 | 2026-12-05 | 10,000 | 5,000 | +5,000 | **4-day gap**, still returns Dec 01 row |\n"
            "| 3 | C-409 | 2026-12-06 | NULL | 10,000 | NULL | Current amount is NULL |\n"
            "| 4 | C-409 | 2026-12-07 | 7,000 | **NULL** | **NULL** | Prior row *exists* with NULL -> **default `0` NOT used!** |\n"
            "| 1 | C-512 | 2026-12-02 | 3,000 | 0 | +3,000 | New partition resets `LAG()` cleanly |"
        ),
        "worked": (
            "**Production Pattern: Balance Delta & Missing-Day Protection**\n"
            "1. Always include `transaction_id` as a tie-breaker in `ORDER BY txn_ts, transaction_id`.\n"
            "2. Wrap `LAG(amount)` with `COALESCE(LAG(amount) OVER (...), 0)` when you want both *missing prior row* AND *NULL prior amount* to become `0`.\n"
            "3. Also fetch `LAG(txn_date)` alongside `LAG(amount)` so downstream logic can compute `days_since_prev_txn` and avoid calling a 14-day-old row 'yesterday'."
        ),
        "code": (
            "-- Safe LAG() with tie-breaker, explicit gap check, and NULL protection\n"
            "WITH ordered AS (\n"
            "  SELECT\n"
            "    customer_id,\n"
            "    transaction_id,\n"
            "    txn_date,\n"
            "    amount,\n"
            "    LAG(amount) OVER (PARTITION BY customer_id ORDER BY txn_date, transaction_id) AS prev_amount,\n"
            "    LAG(txn_date) OVER (PARTITION BY customer_id ORDER BY txn_date, transaction_id) AS prev_date\n"
            "  FROM transactions\n"
            "  WHERE status = 'POSTED'\n"
            ")\n"
            "SELECT\n"
            "  customer_id,\n"
            "  transaction_id,\n"
            "  txn_date,\n"
            "  amount,\n"
            "  prev_date,\n"
            "  COALESCE(prev_amount, 0) AS prev_amount_clean,\n"
            "  amount - COALESCE(prev_amount, 0) AS delta_from_prev_txn\n"
            "FROM ordered\n"
            "ORDER BY customer_id, txn_date, transaction_id;"
        ),
        "edge_cases": (
            "- **Trap 1 (`default` doesn't catch `NULL` values):** `LAG(col, 1, 0)` returns `NULL` if the previous row exists and `col IS NULL`.\n"
            "- **Trap 2 (Filtering before vs. after `LAG()`):** Putting `WHERE amount > 1000` in the same `SELECT` filters rows *before* `LAG()` runs. "
            "If you want `LAG()` over all transactions and *then* filter, compute `LAG()` in a CTE first and filter in the outer query.\n"
            "- **Trap 3 (`IGNORE NULLS`):** Some dialects (Snowflake, BigQuery, Postgres 16+ partial/Oracle) support `LAG(col IGNORE NULLS)`, while SQLite/older Postgres do not. Check dialect support before using it."
        ),
        "spot_the_bug": (
            "```sql\n"
            "SELECT customer_id, txn_date, amount,\n"
            "       amount - LAG(amount, 1, 0) OVER (PARTITION BY customer_id ORDER BY txn_date) AS daily_jump\n"
            "FROM transactions\n"
            "WHERE amount > 5000;\n"
            "```\n"
            "**Three bugs here:** (1) `WHERE amount > 5000` runs *before* `LAG()`, so small transactions disappear from the history; "
            "(2) `ORDER BY txn_date` has no tie-breaker for same-day transactions; "
            "(3) `daily_jump` falsely assumes consecutive rows are consecutive calendar days."
        ),
        "lab": (
            "In **SQL Foundations** or local SQLite: insert 5 rows for one customer with a 5-day gap and one `NULL` amount row. "
            "Run `LAG(amount, 1, 0)` vs `COALESCE(LAG(amount), 0)` and verify row #4's difference."
        ),
        "quiz": {
            "q": "Row 3 has `amount = NULL`. On Row 4, what does `LAG(amount, 1, 0) OVER (ORDER BY id)` return?",
            "options": [
                "0, because the default is 0",
                "NULL, because Row 3 exists and its amount is NULL",
                "It skips Row 3 and returns Row 2's amount",
                "SQL raises a division-by-zero error",
            ],
            "answer": 1,
            "why": "The 3rd argument (`default`) is ONLY used when the offset points outside the partition (e.g., Row 1). When the prior row exists with NULL, `LAG()` returns NULL.",
        },
        "interview": "Explain the difference between `LAG()` and a self-join on performance and readability, why `LAG()` is positional rather than calendar-based, and how `WHERE` interacts with window functions.",
    },
    {
        "id": "sql-lead",
        "title": "The Forward Scout: Mastering LEAD() for Next-Event & Session Gaps",
        "level": "Deep Dive · SQL Window Functions",
        "story": (
            "Compliance needs to know: 'For every customer who opened an FD, how many minutes passed before their next action, "
            "and what was the closing balance right before the next status change?' Dev starts writing a correlated subquery "
            "with `MIN(event_ts) WHERE event_ts > outer.event_ts`. Sera stops him: 'That correlated subquery scans the partition "
            "repeatedly. Use `LEAD()` to read the future row in a single ordered pass.'"
        ),
        "lesson": (
            "**What `LEAD()` does:**\n"
            "`LEAD(expr, offset, default)` is the mirror image of `LAG()`: it peeks **forward** `offset` rows in the ordered partition "
            "while keeping the current row intact.\n\n"
            "**Why `LEAD()` is essential in Banking & Product Analytics:**\n"
            "1. **SCD / Status Validity Windows:** Given state-change events `(account_id, status, changed_at)`, "
            "`LEAD(changed_at) OVER (PARTITION BY account_id ORDER BY changed_at)` gives `valid_to` for every state row! "
            "For the final (currently active) row, `LEAD()` returns `NULL` (or `'9999-12-31'` via default).\n"
            "2. **Time-to-Next-Action & Funnel Drop-off:** Compute `next_event_ts - event_ts` to measure conversion latency or detect rapid-fire bot bursts.\n"
            "3. **Forward-looking Validation:** Detect whether a failed payment was retried and succeeded within the next 5 minutes (`LEAD(status)`).\n\n"
            "**Execution Advantage over Self-Join:**\n"
            "A self-join `t1 JOIN t2 ON t1.id = t2.id AND t2.ts > t1.ts` creates `O(N^2)` pairs per partition before filtering `MIN(t2.ts)`. "
            "`LEAD()` sorts the partition **once** (`O(N log N)`) and scans linearly (`O(N)`)."
        ),
        "trace_table": (
            "| account_id | status   | changed_at | LEAD(changed_at, 1, '9999-12-31') | Interpretation |\n"
            "|------------|----------|------------|-----------------------------------|----------------|\n"
            "| A-101 | PENDING | 2026-12-01 | 2026-12-02 | Active 1 day |\n"
            "| A-101 | ACTIVE  | 2026-12-02 | 2026-12-20 | Active 18 days |\n"
            "| A-101 | FROZEN  | 2026-12-20 | **9999-12-31** | Last row -> no next row -> default sentinel used! |"
        ),
        "worked": (
            "**Building an Effective-Dated History Table with `LEAD()`**\n"
            "When an upstream system only emits state-transition events (no `valid_to` column), a single `LEAD(changed_at)` builds clean `[valid_from, valid_to)` intervals "
            "so historical point-in-time joins never double-count."
        ),
        "code": (
            "-- Turn state-change events into non-overlapping [valid_from, valid_to) intervals\n"
            "SELECT\n"
            "  account_id,\n"
            "  status,\n"
            "  changed_at AS valid_from,\n"
            "  LEAD(changed_at, 1, TIMESTAMP '9999-12-31 00:00:00') OVER (\n"
            "    PARTITION BY account_id\n"
            "    ORDER BY changed_at, event_id\n"
            "  ) AS valid_to,\n"
            "  CASE\n"
            "    WHEN LEAD(changed_at) OVER (PARTITION BY account_id ORDER BY changed_at, event_id) IS NULL\n"
            "    THEN TRUE ELSE FALSE\n"
            "  END AS is_current\n"
            "FROM account_status_events;"
        ),
        "edge_cases": (
            "- **Trap 1 (`ORDER BY` inside `OVER` ≠ final query order):** Always add a query-level `ORDER BY` if callers expect sorted output.\n"
            "- **Trap 2 (Inclusive vs. Half-Open Intervals):** Using `valid_to = LEAD(changed_at)` requires querying with `ts >= valid_from AND ts < valid_to` (half-open) so the exact boundary timestamp doesn't match two rows!\n"
            "- **Trap 3 (`LEAD(x)` in `WHERE`):** Invalid SQL! Window functions evaluate *after* `WHERE` and `GROUP BY`. Wrap in a CTE or subquery first."
        ),
        "spot_the_bug": (
            "```sql\n"
            "SELECT * FROM account_status_events\n"
            "WHERE LEAD(status) OVER (PARTITION BY account_id ORDER BY changed_at) = 'FROZEN';\n"
            "```\n"
            "**Bug:** You cannot use `LEAD()` inside `WHERE` because `WHERE` runs before window functions in SQL's logical execution order. Move `LEAD()` into a CTE and filter in the outer `SELECT`."
        ),
        "lab": (
            "Given 4 status events for `A-101`, build `[valid_from, valid_to)` intervals with `LEAD()` and write a point-in-time query for `2026-12-10` using `>= valid_from AND < valid_to`."
        ),
        "quiz": {
            "q": "Why is `[valid_from, valid_to)` (half-open) safer than `BETWEEN valid_from AND valid_to` when `valid_to` is computed via `LEAD(changed_at)`?",
            "options": [
                "BETWEEN is deprecated in SQL",
                "If a query lands on the exact transition timestamp, BETWEEN would match both the old and new row",
                "LEAD() cannot return timestamps",
                "Half-open intervals automatically create an index",
            ],
            "answer": 1,
            "why": "Since `valid_to` of row N equals `valid_from` of row N+1, `BETWEEN` matches both rows at the exact boundary timestamp, causing a fan-out join.",
        },
        "interview": "How do you convert an event log into an SCD Type 2 effective-dated table in SQL using `LEAD()`, and why is `O(N log N)` `LEAD()` preferred over a self-join?",
    },
    {
        "id": "sql-row-number",
        "title": "The Tie-Breaker: ROW_NUMBER() for Deterministic Deduplication",
        "level": "Deep Dive · SQL Window Functions",
        "story": (
            "An upstream Kafka topic delivered duplicate webhook events for 400 loan repayments. Dev runs `ROW_NUMBER() OVER (PARTITION BY payment_id ORDER BY updated_at DESC)` "
            "and keeps `rn = 1`. Two hours later, re-running the exact same query picks a *different* row for 12 payments that had identical `updated_at` timestamps."
        ),
        "lesson": (
            "**What `ROW_NUMBER()` does:**\n"
            "`ROW_NUMBER()` assigns a **strictly unique, sequential integer (`1, 2, 3, ...`)** to every row within its partition.\n\n"
            "**The Golden Rule of `ROW_NUMBER()`:**\n"
            "Unlike `RANK()` or `DENSE_RANK()`, `ROW_NUMBER()` **never assigns the same number to ties**. "
            "If two rows have identical `ORDER BY` values, the SQL engine breaks the tie **arbitrarily** (based on physical disk/parallel worker order).\n"
            "Therefore, for reproducible pipelines and idempotent merges, the `ORDER BY` inside `ROW_NUMBER()` **must be deterministic** (include a unique key such as `event_id` or `ingested_seq` as the final tie-breaker).\n\n"
            "**Top 3 Production Uses:**\n"
            "1. **Deduplicating Retry/CDC Streams:** Keep `WHERE rn = 1` ordered by `(source_version DESC, ingested_at DESC, event_id DESC)`.\n"
            "2. **Latest-N Per Group:** Top 3 most recent transactions per customer (`WHERE rn <= 3`).\n"
            "3. **Pagination / Batch Chunking:** Assign stable row numbers before slicing pages (though keyset pagination is faster at scale)."
        ),
        "trace_table": (
            "| payment_id | updated_at | event_id | ROW_NUMBER() (no tie-breaker) | ROW_NUMBER() (ORDER BY updated_at DESC, event_id DESC) |\n"
            "|------------|------------|----------|-------------------------------|--------------------------------------------------------|\n"
            "| P-77 | 10:00:00 | E-2 | 1 or 2 (random!) | **1** (always E-2) |\n"
            "| P-77 | 10:00:00 | E-1 | 1 or 2 (random!) | **2** (always E-1) |"
        ),
        "worked": (
            "**Why `ROW_NUMBER()` beats `GROUP BY` for 'Latest Row'**\n"
            "`SELECT payment_id, MAX(updated_at)` only gives you the timestamp—it doesn't easily give you the matching `status`, `amount`, and `channel` from that exact row without another join. "
            "`ROW_NUMBER()` carries the *entire winning row* in one pass."
        ),
        "code": (
            "-- Deterministic deduplication: keep exact latest event per payment_id\n"
            "WITH ranked AS (\n"
            "  SELECT\n"
            "    payment_id,\n"
            "    amount,\n"
            "    status,\n"
            "    updated_at,\n"
            "    event_id,\n"
            "    ROW_NUMBER() OVER (\n"
            "      PARTITION BY payment_id\n"
            "      ORDER BY updated_at DESC, event_id DESC\n"
            "    ) AS rn\n"
            "  FROM raw_payment_events\n"
            ")\n"
            "SELECT payment_id, amount, status, updated_at, event_id\n"
            "FROM ranked\n"
            "WHERE rn = 1;"
        ),
        "edge_cases": (
            "- **Trap 1 (Non-deterministic ties):** Re-running a Spark/Snowflake/Postgres query without a unique tie-breaker can flip winners silently.\n"
            "- **Trap 2 (`NULL` in `ORDER BY DESC`):** In Postgres/Oracle/Snowflake, `DESC` puts `NULL` **FIRST** by default! In SQL Server/SQLite/MySQL, `DESC` puts `NULL` **LAST**. Always write `NULLS LAST` (or `COALESCE`) explicitly.\n"
            "- **Trap 3 (Using `ROW_NUMBER()` when business wants ties):** If two branches tie for #1 revenue and both deserve the #1 award, `ROW_NUMBER()` unfairly drops one—use `RANK()` or `DENSE_RANK()`."
        ),
        "spot_the_bug": (
            "```sql\n"
            "WITH ranked AS (\n"
            "  SELECT *, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS rn\n"
            "  FROM transactions\n"
            ")\n"
            "SELECT * FROM ranked WHERE rn = 1;\n"
            "```\n"
            "**Two bugs:** (1) If `amount` can be `NULL`, dialects like Postgres put `NULL` first in `ORDER BY amount DESC`, picking a `NULL` row as `rn = 1`! "
            "(2) If two transactions tie for the same `amount`, the winner is non-deterministic without `, transaction_id DESC`."
        ),
        "lab": (
            "Insert two rows with the same `payment_id` and identical `updated_at`, plus one row with `updated_at = NULL`. "
            "Write a deterministic `ROW_NUMBER()` deduplication query that ignores `NULL` timestamps and breaks ties by `event_id DESC`."
        ),
        "quiz": {
            "q": "In PostgreSQL, what happens if you run `ROW_NUMBER() OVER (PARTITION BY id ORDER BY updated_at DESC)` when one row has `updated_at = NULL`?",
            "options": [
                "NULL rows are ignored automatically",
                "NULL sorts FIRST in DESC order by default, so the NULL row gets rn = 1!",
                "PostgreSQL raises an error",
                "ROW_NUMBER() returns NULL",
            ],
            "answer": 1,
            "why": "In Postgres/Oracle/Snowflake, `NULLS FIRST` is the default for `DESC`. Always specify `NULLS LAST` when picking the latest non-null timestamp.",
        },
        "interview": "When do you use `ROW_NUMBER()` vs `RANK()` vs `DENSE_RANK()`? How do you make `ROW_NUMBER()` deduplication 100% deterministic and safe against NULLs?",
    },
    {
        "id": "sql-rank",
        "title": "The Podium With Gaps: RANK() & Tie Semantics",
        "level": "Deep Dive · SQL Window Functions",
        "story": (
            "The Meridian Sales Council awards bonuses to the top 3 relationship managers per region. "
            "Two managers tie for 1st place at ₹9.2 Cr, and the next manager closes ₹8.8 Cr. "
            "Dev asks: 'Should the ₹8.8 Cr manager be Rank 2 or Rank 3?' Sera replies: 'On an Olympic podium, two golds leave no silver. "
            "The third person stands on step 3. That is `RANK()`.'"
        ),
        "lesson": (
            "**What `RANK()` does:**\n"
            "`RANK()` gives identical `ORDER BY` values (**peers**) the **exact same rank**, and **skips** the next numbers by the count of tied rows (`1, 1, 3, 4`).\n\n"
            "**Why `RANK()` matters:**\n"
            "- Reflects true ordinal position: if 2 people are ahead of you, you are 3rd (`RANK() = 3`), even if those 2 tied for 1st.\n"
            "- **No arguments:** `RANK()` takes empty parentheses `RANK() OVER (...)`.\n"
            "- **Watch out for `WHERE rnk <= 3`:** If 4 managers tie for 1st, `WHERE rnk <= 3` returns **all 4** (and nobody at rank 2 or 3). "
            "Be explicit with stakeholders: do they want *at most 3 people* (`ROW_NUMBER()`), *top 3 positions including ties* (`RANK()`), or *top 3 distinct score tiers* (`DENSE_RANK()`)?"
        ),
        "trace_table": (
            "| rm_name | region | revenue_cr | ROW_NUMBER() | RANK() | DENSE_RANK() |\n"
            "|---------|--------|-----------:|-------------:|-------:|-------------:|\n"
            "| Asha | West | 9.2 | 1 | **1** | 1 |\n"
            "| Kabir | West | 9.2 | 2 | **1** | 1 |\n"
            "| Priya | West | 8.8 | 3 | **3** | 2 |\n"
            "| Rohan | West | 8.1 | 4 | **4** | 3 |"
        ),
        "worked": (
            "**Why you should aggregate BEFORE ranking**\n"
            "If `fact_deals` has multiple deals per RM, never run `RANK() OVER (ORDER BY deal_amount DESC)` and label it 'RM Rank'. "
            "First aggregate to `(region, rm_id)` grain in a CTE (`SUM(deal_amount) AS total_rev`), *then* apply `RANK()`."
        ),
        "code": (
            "-- Aggregate to RM grain first, then compute regional RANK()\n"
            "WITH rm_totals AS (\n"
            "  SELECT region, rm_id, SUM(deal_amount) AS total_revenue\n"
            "  FROM fact_deals\n"
            "  GROUP BY region, rm_id\n"
            ")\n"
            "SELECT\n"
            "  region,\n"
            "  rm_id,\n"
            "  total_revenue,\n"
            "  RANK() OVER (PARTITION BY region ORDER BY total_revenue DESC) AS regional_rank\n"
            "FROM rm_totals\n"
            "ORDER BY region, regional_rank, rm_id;"
        ),
        "edge_cases": (
            "- **Trap 1 (Tie-breaker defeats `RANK()`):** If you add `, rm_id` to `ORDER BY` inside `RANK()`, there are no longer any ties—`RANK()` silently behaves like `ROW_NUMBER()`!\n"
            "- **Trap 2 (All `NULL`s are peers):** Two `NULL` values in `ORDER BY` are treated as equal peers by `RANK()`, so both receive the same rank.\n"
            "- **Trap 3 (Budget surprise with ties):** `WHERE regional_rank <= 3` can return more than 3 rows if ties occur at rank 1, 2, or 3."
        ),
        "spot_the_bug": (
            "```sql\n"
            "SELECT rm_id, total_revenue,\n"
            "       RANK() OVER (PARTITION BY region ORDER BY total_revenue DESC, rm_id ASC) AS rnk\n"
            "FROM rm_totals;\n"
            "```\n"
            "**Bug:** Adding `rm_id ASC` inside `RANK()`'s `ORDER BY` makes every row unique, destroying tie detection! Keep tie-breakers in `ROW_NUMBER()`, NOT inside `RANK()` or `DENSE_RANK()`."
        ),
        "lab": (
            "Create 5 rows with revenue `(100, 100, 90, 90, 80)` and run `ROW_NUMBER()`, `RANK()`, and `DENSE_RANK()` side-by-side. "
            "Observe which rows pass `WHERE rnk <= 3` for each function."
        ),
        "quiz": {
            "q": "Scores are `100, 100, 90, 80`. What does `RANK()` return?",
            "options": [
                "1, 2, 3, 4",
                "1, 1, 2, 3",
                "1, 1, 3, 4",
                "1, 2, 2, 4",
            ],
            "answer": 2,
            "why": "`RANK()` assigns 1 to both 100s, skips 2, and assigns 3 to 90 and 4 to 80.",
        },
        "interview": "Why would adding a primary key to `RANK() OVER (ORDER BY score DESC, id)` be a bug, whereas omitting it in `ROW_NUMBER()` is a bug?",
    },
    {
        "id": "sql-dense-rank",
        "title": "No-Gap Tiers: DENSE_RANK() for Top-N Distinct Values",
        "level": "Deep Dive · SQL Window Functions",
        "story": (
            "HR asks: 'Give me all employees in the Top 3 salary tiers of each department.' "
            "In Engineering, two Staff Engineers earn ₹80L and one Principal earns ₹95L. With `RANK()`, ₹70L gets rank 4 and is excluded—even though only 2 distinct salary tiers sit above it! "
            "Sera points to `DENSE_RANK()`: 'When the question asks for Top-N *distinct values or tiers*, never leave gaps.'"
        ),
        "lesson": (
            "**What `DENSE_RANK()` does:**\n"
            "`DENSE_RANK()` assigns the same rank to tied peers (just like `RANK()`), **without leaving any gaps** in the numbering (`1, 1, 2, 3`).\n\n"
            "**Classic Interview Question: Top-N Distinct Values Per Group**\n"
            "\"Find the top 3 highest *distinct* salaries per department (including all employees earning those salaries).\"\n"
            "- `ROW_NUMBER() <= 3`: Wrong — drops tied employees and could stop at 1 salary tier if 3 people tie!\n"
            "- `RANK() <= 3`: Wrong — if 3 people tie at tier 1, tier 2 gets `RANK = 4` and is missed!\n"
            "- **`DENSE_RANK() <= 3`**: **Exact** — tier 1 = highest salary, tier 2 = second-highest salary, tier 3 = third-highest salary.\n\n"
            "**Bonus Trick: Counting Distinct Values in a Window (`COUNT(DISTINCT)` replacement)**\n"
            "Many SQL dialects (including SQLite and older Postgres) disallow `COUNT(DISTINCT col) OVER (...)`. "
            "You can compute `DENSE_RANK()` ascending + `DENSE_RANK()` descending, or `MAX(dr)` to get exact distinct counts in one window pass!"
        ),
        "trace_table": (
            "| dept | employee | salary_lpa | RANK() | DENSE_RANK() | Included in `DENSE_RANK() <= 3`? |\n"
            "|------|----------|-----------:|-------:|-------------:|----------------------------------|\n"
            "| Eng | Meera | 95 | 1 | **1** | Yes (Tier 1) |\n"
            "| Eng | Arjun | 80 | 2 | **2** | Yes (Tier 2) |\n"
            "| Eng | Dev   | 80 | 2 | **2** | Yes (Tier 2) |\n"
            "| Eng | Tina  | 70 | **4** | **3** | **Yes (Tier 3 — RANK() would have missed Tina!)** |\n"
            "| Eng | Kabir | 65 | 5 | **4** | No |"
        ),
        "worked": (
            "**Choosing Between `ROW_NUMBER`, `RANK`, and `DENSE_RANK` in 5 Seconds:**\n"
            "- Need **exactly N rows** (dedup / pagination)? → `ROW_NUMBER()` + unique tie-breaker.\n"
            "- Need **competition/podium placement** (ties push next person down)? → `RANK()`.\n"
            "- Need **Top-N distinct tiers/buckets** (never skip a tier)? → `DENSE_RANK()`."
        ),
        "code": (
            "-- Top 3 distinct salary tiers per department (LeetCode 185 / Banking Compensation Pattern)\n"
            "WITH tiered AS (\n"
            "  SELECT\n"
            "    dept_id,\n"
            "    employee_name,\n"
            "    salary,\n"
            "    DENSE_RANK() OVER (\n"
            "      PARTITION BY dept_id\n"
            "      ORDER BY salary DESC\n"
            "    ) AS salary_tier\n"
            "  FROM employees\n"
            "  WHERE salary IS NOT NULL\n"
            ")\n"
            "SELECT dept_id, employee_name, salary, salary_tier\n"
            "FROM tiered\n"
            "WHERE salary_tier <= 3\n"
            "ORDER BY dept_id, salary_tier, employee_name;"
        ),
        "edge_cases": (
            "- **Trap 1 (Missing `WHERE salary IS NOT NULL`):** If `salary` has `NULL`s and dialect sorts `NULLS FIRST` on `DESC`, `NULL` becomes Tier 1!\n"
            "- **Trap 2 (Granularity mismatch):** If an employee has 2 rows (e.g. from a join to allowances), `DENSE_RANK()` still works on `salary`, but your final output duplicates the employee.\n"
            "- **Trap 3 (Mixing up `RANK` vs `DENSE_RANK` under pressure):** Remember *DENSE = no gaps (dense packing of numbers)*."
        ),
        "spot_the_bug": (
            "```sql\n"
            "-- Prompt: Return all employees in the Top 3 distinct salaries per department.\n"
            "SELECT dept_id, employee_name, salary\n"
            "FROM (\n"
            "  SELECT *, RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS r\n"
            "  FROM employees\n"
            ") t WHERE r <= 3;\n"
            "```\n"
            "**Bug:** `RANK()` skips numbers after ties. If 3 people earn ₹95L, the 2nd highest salary (₹80L) gets `r = 4` and gets dropped! Replace `RANK()` with `DENSE_RANK()`."
        ),
        "lab": (
            "Run the `Eng` table above in SQLite: verify that `RANK() <= 3` misses Tina (`70 LPA`), while `DENSE_RANK() <= 3` includes Meera, Arjun, Dev, and Tina."
        ),
        "quiz": {
            "q": "Which function should you use to find all employees earning one of the Top 3 *distinct* salaries in each department?",
            "options": [
                "ROW_NUMBER()",
                "RANK()",
                "DENSE_RANK()",
                "LAG()",
            ],
            "answer": 2,
            "why": "`DENSE_RANK()` never leaves gaps after ties, so `<= 3` always captures the top 3 distinct salary values.",
        },
        "interview": "Compare `ROW_NUMBER()`, `RANK()`, and `DENSE_RANK()` on `(95, 80, 80, 70)` and explain a real business scenario where picking the wrong one produces a silent reporting bug.",
    },
    {
        "id": "sql-frames",
        "title": "The Sliding Lens: Window Frames (ROWS vs RANGE & The LAST_VALUE Trap)",
        "level": "Deep Dive · SQL Window Functions",
        "story": (
            "Dev writes `LAST_VALUE(balance) OVER (PARTITION BY account_id ORDER BY txn_date)` expecting the month-end balance on every row. "
            "Instead, every row prints its *own* balance! 'My `LAST_VALUE` is broken!' he yells. Sera smiles: "
            "'It's not broken—you forgot the default window frame stops at `CURRENT ROW` whenever `ORDER BY` is present.'"
        ),
        "lesson": (
            "**The Most Common Hidden Trap in SQL Window Functions:**\n"
            "Whenever you include `ORDER BY` inside `OVER (...)` **without** specifying a frame clause, SQL defaults to:\n"
            "`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.\n\n"
            "Look what that means for `LAST_VALUE(col)`: the 'last value' in a frame ending at `CURRENT ROW` is **just the current row** (or its peer)! "
            "To see the true final row of the partition, you **must** write:\n"
            "`ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`.\n\n"
            "**`ROWS` vs. `RANGE` (Know This Cold for Senior Loops):**\n"
            "- **`ROWS`:** Counts **physical rows** relative to the current row (`ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` = current row + 2 previous rows, always at most 3 rows).\n"
            "- **`RANGE`:** Groups **logical peers** (rows with the same `ORDER BY` value, or within a numeric/interval distance). "
            "If 5 transactions share the same `txn_date`, `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` includes **all 5** peers in the running sum on every one of those 5 rows—creating stepped jumps instead of smooth row-by-row running totals!"
        ),
        "trace_table": (
            "| txn_date | amount | SUM with `ROWS` (unbounded->current) | SUM with `RANGE` (default!) | Why they differ |\n"
            "|----------|-------:|-------------------------------------:|----------------------------:|-----------------|\n"
            "| Dec 01 | 100 | 100 | 100 | Single row |\n"
            "| Dec 02 | 200 | 300 | **550** | Dec 02 has a peer! `RANGE` includes both Dec 02 rows |\n"
            "| Dec 02 | 250 | 550 | **550** | Same peer value -> same `RANGE` sum |"
        ),
        "worked": (
            "**3 Essential Frame Templates to Memorize:**\n"
            "1. **True Row-by-Row Running Total:** `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` (with deterministic tie-breaker).\n"
            "2. **3-Event Moving Average:** `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`.\n"
            "3. **Full-Partition Final Value (`LAST_VALUE`):** `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`."
        ),
        "code": (
            "-- Compare default RANGE vs explicit ROWS, and fix LAST_VALUE\n"
            "SELECT\n"
            "  account_id,\n"
            "  txn_date,\n"
            "  txn_id,\n"
            "  amount,\n"
            "  SUM(amount) OVER (\n"
            "    PARTITION BY account_id\n"
            "    ORDER BY txn_date, txn_id\n"
            "    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW\n"
            "  ) AS exact_running_total,\n"
            "  AVG(amount) OVER (\n"
            "    PARTITION BY account_id\n"
            "    ORDER BY txn_date, txn_id\n"
            "    ROWS BETWEEN 2 PRECEDING AND CURRENT ROW\n"
            "  ) AS rolling_3_txn_avg,\n"
            "  LAST_VALUE(amount) OVER (\n"
            "    PARTITION BY account_id\n"
            "    ORDER BY txn_date, txn_id\n"
            "    ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING\n"
            "  ) AS final_txn_amount\n"
            "FROM transactions;"
        ),
        "edge_cases": (
            "- **Trap 1 (`LAST_VALUE` without explicit frame):** Almost always returns the current row instead of the partition's last row.\n"
            "- **Trap 2 (`RANGE` with ties):** Causes identical `ORDER BY` dates to jump together in running sums.\n"
            "- **Trap 3 (`ROWS BETWEEN 6 PRECEDING AND CURRENT ROW` ≠ 7-day average):** If days are missing, `6 PRECEDING` averages 7 *events*, not 7 *days*. Use a date spine or `RANGE BETWEEN INTERVAL '6' DAY PRECEDING AND CURRENT ROW`."
        ),
        "spot_the_bug": (
            "```sql\n"
            "SELECT account_id, txn_date,\n"
            "       LAST_VALUE(balance) OVER (PARTITION BY account_id ORDER BY txn_date) AS closing_balance\n"
            "FROM daily_balances;\n"
            "```\n"
            "**Bug:** Missing frame clause! Because `ORDER BY` is present, the frame defaults to `UNBOUNDED PRECEDING AND CURRENT ROW`, so `closing_balance` just echoes each day's own balance. Add `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`."
        ),
        "lab": (
            "Insert two transactions on the same `txn_date` and compare `SUM(amount) OVER (ORDER BY txn_date)` (default `RANGE`) against `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`."
        ),
        "quiz": {
            "q": "Why does `LAST_VALUE(x) OVER (PARTITION BY a ORDER BY b)` usually return the current row's `x` instead of the partition's final `x`?",
            "options": [
                "LAST_VALUE() is only supported in MySQL",
                "With ORDER BY present, the default frame stops at CURRENT ROW unless you specify UNBOUNDED FOLLOWING",
                "PARTITION BY disables LAST_VALUE()",
                "It sorts in descending order automatically",
            ],
            "answer": 1,
            "why": "Always add `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` (or reverse the sort with `FIRST_VALUE`) to get the true last value.",
        },
        "interview": "Explain the difference between `ROWS` and `RANGE` frames, why `LAST_VALUE()` catches people off guard, and when `RANGE BETWEEN INTERVAL ...` is better than `ROWS`.",
    },
]
