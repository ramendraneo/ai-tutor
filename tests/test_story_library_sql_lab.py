from tutor.sql_foundations import DIAGNOSTIC, run_query


def test_sql_foundation_diagnostic_is_objective_and_complete():
    assert len(DIAGNOSTIC) == 12
    for question in DIAGNOSTIC:
        assert len(question['opts']) == 4
        assert 0 <= question['a'] < 4
        assert question['why']


def test_meridian_sql_sandbox_default_query_runs():
    columns, rows = run_query('SELECT customer_id, customer_name FROM customers ORDER BY customer_id;')
    assert columns == ['customer_id', 'customer_name']
    assert len(rows) == 5
    assert rows[0] == ('C101', 'Asha')


def test_sql_sandbox_rejects_mutating_or_multiple_statements():
    try:
        run_query('DELETE FROM customers;')
    except ValueError:
        pass
    else:
        raise AssertionError('Mutating SQL must be rejected')
    try:
        run_query('SELECT 1; SELECT 2;')
    except ValueError:
        pass
    else:
        raise AssertionError('Multiple statements must be rejected')
