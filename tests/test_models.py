import sqlite3
import pytest

from expense_tracker.models import (
    BudgetRepository,
    CategoryRepository,
    Expense,
    ExpenseRepository,
)


def test_add_and_get_expense(tmp_db):
    cat_id = CategoryRepository.create("Food")
    eid = ExpenseRepository.create(
        Expense(amount=12.50, description="Lunch", date="2024-05-01", category_id=cat_id)
    )
    e = ExpenseRepository.get(eid)
    assert e is not None
    assert e.amount == 12.50
    assert e.category_name == "Food"


def test_update_expense(tmp_db):
    eid = ExpenseRepository.create(Expense(amount=10, description="x", date="2024-05-01"))
    assert ExpenseRepository.update(eid, amount=20, description="y") is True
    e = ExpenseRepository.get(eid)
    assert e.amount == 20 and e.description == "y"


def test_delete_expense(tmp_db):
    eid = ExpenseRepository.create(Expense(amount=10, description="x", date="2024-05-01"))
    assert ExpenseRepository.delete(eid) is True
    assert ExpenseRepository.get(eid) is None


def test_list_with_filters(tmp_db):
    c1 = CategoryRepository.create("Food")
    c2 = CategoryRepository.create("Transport")
    ExpenseRepository.create(Expense(10, "a", "2024-05-01", c1))
    ExpenseRepository.create(Expense(20, "b", "2024-05-15", c2))
    ExpenseRepository.create(Expense(30, "c", "2024-06-01", c1))

    assert len(ExpenseRepository.list(start_date="2024-05-01", end_date="2024-05-31")) == 2
    assert len(ExpenseRepository.list(category_id=c1)) == 2


def test_budget_set_and_get(tmp_db):
    BudgetRepository.set_budget("2024-05", 500.0)
    assert BudgetRepository.get_budget("2024-05") == 500.0
    BudgetRepository.set_budget("2024-05", 750.0)  # upsert
    assert BudgetRepository.get_budget("2024-05") == 750.0

# Edge Case Test 1: Zero expense amount
def test_expense_rejects_zero_amount(tmp_db):
    expense = Expense(
        amount=0,
        description="Lunch",
        date="2024-05-03"
    )

    with pytest.raises(sqlite3.IntegrityError, match="CHECK constraint failed"):
        ExpenseRepository.create(expense)

# Edge Case Test 2: Negative expense amount
def test_expense_rejects_negative_amount(tmp_db):
    expense = Expense(
        amount=-500,
        description="Invalid Expense",
        date="2024-05-03"
    )

    with pytest.raises(sqlite3.IntegrityError, match="CHECK constraint failed"):
        ExpenseRepository.create(expense)

# Edge Case Test 3: Empty expense description
def test_expense_rejects_empty_description(tmp_db):
    expense = Expense(
        amount=100,
        description="",
        date="2024-05-03"
    )

    with pytest.raises(ValueError, match="description is required"):
        ExpenseRepository.create(expense)

# Edge Case Test 4: Invalid expense date
def test_expense_rejects_invalid_date(tmp_db):
    expense = Expense(
        amount=100,
        description="Lunch",
        date="2024-13-45"
    )

    with pytest.raises(ValueError, match="valid ISO date"):
        ExpenseRepository.create(expense)

# Edge Case Test 5: Extremely large expense amount
def test_expense_accepts_large_amount(tmp_db):
    large_amount = 999999999999.99

    expense = Expense(
        amount=large_amount,
        description="Large Expense",
        date="2024-05-03"
    )

    expense_id = ExpenseRepository.create(expense)

    saved_expense = ExpenseRepository.get(expense_id)

    assert saved_expense is not None
    assert saved_expense.amount == large_amount
