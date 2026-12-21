"""Dedicated, deep-dive SQL Refresher page for AXIOM."""
from __future__ import annotations

import streamlit as st

SQL_REFRESHER_SECTIONS = [
    {
        "id": "exec_order",
        "title": "1. SQL Logical Execution Order (Why Queries Fail Silently)",
        "summary": (
            "You **write** `SELECT ... FROM ... WHERE ... GROUP BY ... ORDER BY ...`, "
            "but SQL **evaluates** your query in a completely different order:"
        ),
        "table": (
            "| Step | Clause | What Happens | Common Trap |\n"
            "|-----:|--------|--------------|-------------|\n"
            "| 1 | `FROM` / `JOIN` | Builds combined row set | Fan-out join multiplies rows before `SUM()` |\n"
            "| 2 | `WHERE` | Filters individual rows | Cannot reference `SELECT` aliases or window functions |\n"
            "| 3 | `GROUP BY` | Collapses rows to group grain | Non-grouped columns must be aggregated |\n"
            "| 4 | `HAVING` | Filters groups | Use `WHERE` for row filters, `HAVING` for aggregate filters |\n"
            "| 5 | `SELECT` + **Window Functions** | Evaluates `LAG`, `LEAD`, `RANK`, `SUM() OVER` | Runs *after* `WHERE`/`GROUP BY` |\n"
            "| 6 | `DISTINCT` | Deduplicates final projection | Never use `DISTINCT` to hide a broken join |\n"
            "| 7 | `ORDER BY` / `LIMIT` | Sorts and slices final output | Window `ORDER BY` does NOT guarantee final query order |"
        ),
        "code": (
            "-- Filter on a window function using a CTE (because WHERE runs before SELECT)\n"
            "WITH ranked_txns AS (\n"
            "  SELECT\n"
            "    customer_id,\n"
            "    transaction_id,\n"
            "    amount,\n"
            "    ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY txn_ts DESC, transaction_id DESC) AS rn\n"
            "  FROM transactions\n"
            ")\n"
            "SELECT customer_id, transaction_id, amount\n"
            "FROM ranked_txns\n"
            "WHERE rn = 1;"
        ),
    },
    {
        "id": "grain_nulls",
        "title": "2. Grain, Join Cardinality & Three-Valued NULL Logic",
        "summary": (
            "90% of wrong banking dashboards come from **unverified join grain** or **NULL comparisons**."
        ),
        "table": (
            "| Concept | Rule to Remember | Safe Pattern |\n"
            "|---------|------------------|--------------|\n"
            "| **Grain** | State what *one row* means before writing a join | Aggregate 1-to-many child tables *before* joining, or use `EXISTS` |\n"
            "| **`NULL` equality** | `col = NULL` and `col <> 10` evaluate to `UNKNOWN` for `NULL` rows | Use `IS NULL`, `IS NOT NULL`, or `COALESCE(col, 0)` |\n"
            "| **`NOT IN` + `NULL`** | `WHERE id NOT IN (1, 2, NULL)` returns **0 rows**! | Always use `NOT EXISTS` instead of `NOT IN` |\n"
            "| **`COUNT(*)` vs `COUNT(col)`** | `COUNT(*)` counts all rows (including NULLs); `COUNT(col)` skips NULLs | Use `COUNT(t.txn_id)` after `LEFT JOIN` |\n"
            "| **`DESC` + `NULL`s** | Postgres/Snowflake/Oracle sort `NULL` **FIRST** in `DESC` | Write `ORDER BY col DESC NULLS LAST` explicitly |"
        ),
        "code": (
            "-- Safe anti-join (immune to NULLs in subquery)\n"
            "SELECT c.customer_id\n"
            "FROM customers c\n"
            "WHERE NOT EXISTS (\n"
            "  SELECT 1 FROM blacklisted_customers b\n"
            "  WHERE b.customer_id = c.customer_id\n"
            ");"
        ),
    },
    {
        "id": "window_compare",
        "title": "3. Window Functions Side-by-Side (LAG, LEAD, ROW_NUMBER, RANK, DENSE_RANK)",
        "summary": (
            "Sample scores inside one department: **`100, 90, 90, 80`**. Compare every function on the exact same rows:"
        ),
        "table": (
            "| Row | Score | `ROW_NUMBER()` | `RANK()` | `DENSE_RANK()` | `LAG(score, 1, 0)` | `LEAD(score)` |\n"
            "|----:|------:|---------------:|---------:|---------------:|-------------------:|--------------:|\n"
            "| 1 | 100 | 1 | 1 | 1 | 0 (no prior row) | 90 |\n"
            "| 2 | 90  | 2 | 2 | 2 | 100 | 90 |\n"
            "| 3 | 90  | 3 | 2 | 2 | 90 | 80 |\n"
            "| 4 | 80  | 4 | **4** | **3** | 90 | NULL (no next row) |"
        ),
        "code": (
            "-- Pick the right tool in 3 seconds:\n"
            "-- 1. Dedup / exactly N rows?     -> ROW_NUMBER() + unique tie-breaker\n"
            "-- 2. Podium with gaps (1,1,3)?    -> RANK()\n"
            "-- 3. Top-N distinct tiers (1,1,2)?-> DENSE_RANK()\n"
            "-- 4. Previous / next row?         -> LAG() / LEAD() (positional, not calendar!)"
        ),
    },
    {
        "id": "frames_cheat",
        "title": "4. Window Frames: ROWS vs RANGE & The LAST_VALUE() Trap",
        "summary": (
            "Whenever `ORDER BY` is inside `OVER (...)`, SQL defaults to `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`."
        ),
        "table": (
            "| Need | Frame Clause | Why |\n"
            "|------|--------------|-----|\n"
            "| Exact row-by-row running total | `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` | Avoids `RANGE` jumping on tied dates |\n"
            "| 3-event moving average | `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` | Always averages current + 2 prior rows |\n"
            "| Partition's true `LAST_VALUE` | `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` | Default frame stops at `CURRENT ROW`! |"
        ),
        "code": (
            "SELECT\n"
            "  account_id,\n"
            "  txn_date,\n"
            "  amount,\n"
            "  SUM(amount) OVER (\n"
            "    PARTITION BY account_id\n"
            "    ORDER BY txn_date, txn_id\n"
            "    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW\n"
            "  ) AS running_total,\n"
            "  LAST_VALUE(amount) OVER (\n"
            "    PARTITION BY account_id\n"
            "    ORDER BY txn_date, txn_id\n"
            "    ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING\n"
            "  ) AS final_amount\n"
            "FROM transactions;"
        ),
    },
]

REFRESHER_DRILLS = [
    {
        "id": "ref_notin",
        "q": "If `subquery` returns `(1, 2, NULL)`, what does `WHERE id NOT IN (SELECT id FROM subquery)` return?",
        "options": [
            "All rows except 1 and 2",
            "Zero rows, because `id <> NULL` evaluates to UNKNOWN",
            "Only NULL rows",
            "A syntax error",
        ],
        "answer": 1,
        "why": "In three-valued logic, `x NOT IN (1, 2, NULL)` expands to `x <> 1 AND x <> 2 AND x <> NULL`, which can never be TRUE. Use `NOT EXISTS`.",
    },
    {
        "id": "ref_dense",
        "q": "You need all employees in the Top 2 *distinct* salary tiers per team. Salaries are `120, 120, 100`. Which function keeps `100`?",
        "options": ["ROW_NUMBER() <= 2", "RANK() <= 2", "DENSE_RANK() <= 2", "LAG() <= 2"],
        "answer": 2,
        "why": "`ROW_NUMBER()` stops at the two 120s; `RANK()` gives 100 rank 3; `DENSE_RANK()` gives 100 rank 2.",
    },
    {
        "id": "ref_last",
        "q": "Why does `LAST_VALUE(amount) OVER (PARTITION BY acct ORDER BY dt)` return the current row's amount?",
        "options": [
            "Because the default frame with ORDER BY ends at CURRENT ROW",
            "Because LAST_VALUE is an alias for CURRENT_VALUE",
            "Because PARTITION BY resets on every row",
            "Because ORDER BY sorts descending",
        ],
        "answer": 0,
        "why": "Add `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` so the frame sees the entire partition.",
    },
]


def render_sql_refresher_page() -> None:
    """Render the dedicated SQL Refresher & Cheat-Sheet page."""
    st.markdown(
        '<div class="hero-title">🔄 SQL Refresher & Cheat-Sheet</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-sub">Fast, deep reset on SQL execution order, grain, NULL traps, '
        "window functions, and frame clauses before you tackle timed problems.</div>",
        unsafe_allow_html=True,
    )

    nav_col1, nav_col2, nav_col3 = st.columns(3)
    if nav_col1.button("🧭 Open SQL Foundations (Live Sandbox) →", key="ref_to_sql_found"):
        st.session_state.pending_nav = "🧭 SQL Foundations"
        st.rerun()
    if nav_col2.button("🗄️ Open SQL Advanced Lessons →", key="ref_to_sql_adv"):
        st.session_state.pending_nav = "🗄️ SQL Advanced"
        st.rerun()
    if nav_col3.button("📚 Open Deep Window Chapters →", key="ref_to_meridian"):
        st.session_state.pending_nav = "📚 Meridian Technical Library"
        st.rerun()

    st.markdown("---")
    for sec in SQL_REFRESHER_SECTIONS:
        with st.expander(sec["title"], expanded=True):
            st.markdown(sec["summary"])
            st.markdown(sec["table"])
            st.code(sec["code"], language="sql")

    st.markdown("---")
    st.subheader("⚡ 3-Question Refresher Check (No Typing)")
    with st.form("sql_refresher_quiz_form"):
        picks = {}
        for idx, item in enumerate(REFRESHER_DRILLS, start=1):
            choice = st.radio(
                f"**Q{idx}. {item['q']}**",
                options=list(range(len(item["options"]))),
                format_func=lambda opt_i, opts=item["options"]: opts[opt_i],
                index=None,
                key=f"sql_ref_q_{item['id']}",
            )
            if choice is not None:
                picks[item["id"]] = choice
        submitted = st.form_submit_button("Check my refresher score →", type="primary")

    if submitted:
        if len(picks) < len(REFRESHER_DRILLS):
            st.warning("Select an answer for all 3 questions first.")
        else:
            score = sum(picks[q["id"]] == q["answer"] for q in REFRESHER_DRILLS)
            if score == len(REFRESHER_DRILLS):
                st.success(f"🚀 {score}/{len(REFRESHER_DRILLS)} — Refresher mastered! Jump into SQL Foundations or Meridian Technical Library.")
            else:
                st.warning(f"🛠️ {score}/{len(REFRESHER_DRILLS)} — Review the explanations below:")
            for q in REFRESHER_DRILLS:
                if picks[q["id"]] != q["answer"]:
                    st.markdown(f"- **{q['q']}**\n  - ✅ Correct: *{q['options'][q['answer']]}*\n  - 💡 {q['why']}")
