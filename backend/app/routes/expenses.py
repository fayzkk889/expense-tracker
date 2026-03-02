"""Expense API endpoints."""
import logging
from datetime import datetime

from flask import Blueprint, jsonify, request, abort
from marshmallow import ValidationError
from sqlalchemy import func

from app.extensions import db
from app.models.expense import Expense
from app.models.category import Category
from app.schemas.expense import ExpenseSchema

logger = logging.getLogger(__name__)

expenses_bp = Blueprint("expenses", __name__)

expense_schema = ExpenseSchema()
expenses_list_schema = ExpenseSchema(many=True)


@expenses_bp.route("/expenses", methods=["GET"])
def list_expenses():
    """Return expenses with optional filtering and sorting."""
    query = Expense.query

    category_id = request.args.get("category_id", type=int)
    if category_id:
        query = query.filter(Expense.category_id == category_id)

    start_date = request.args.get("start_date")
    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            query = query.filter(Expense.date >= start)
        except ValueError:
            abort(400, description="Invalid start_date format. Use YYYY-MM-DD.")

    end_date = request.args.get("end_date")
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            query = query.filter(Expense.date <= end)
        except ValueError:
            abort(400, description="Invalid end_date format. Use YYYY-MM-DD.")

    sort_field = request.args.get("sort", "date")
    order = request.args.get("order", "desc")
    sort_column = Expense.date if sort_field == "date" else Expense.amount
    query = query.order_by(
        sort_column.asc() if order == "asc" else sort_column.desc()
    )

    expenses = query.all()
    return jsonify(expenses_list_schema.dump(expenses)), 200


@expenses_bp.route("/expenses/<int:expense_id>", methods=["GET"])
def get_expense(expense_id: int):
    """Return a single expense by ID."""
    expense = db.session.get(Expense, expense_id)
    if not expense:
        abort(404, description="Expense not found")
    return jsonify(expense_schema.dump(expense)), 200


@expenses_bp.route("/expenses", methods=["POST"])
def create_expense():
    """Create a new expense."""
    json_data = request.get_json(silent=True)
    if not json_data:
        abort(400, description="Request body is required")

    try:
        data = expense_schema.load(json_data)
    except ValidationError as err:
        logger.info(f"Expense validation failed: {err.messages}")
        abort(400, description={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Validation failed",
                "details": err.messages,
            }
        })

    expense = Expense(**data)
    db.session.add(expense)
    db.session.commit()
    logger.info(f"Created expense: {expense.description} (${expense.amount})")
    return jsonify(expense_schema.dump(expense)), 201


@expenses_bp.route("/expenses/<int:expense_id>", methods=["PUT"])
def update_expense(expense_id: int):
    """Update an existing expense."""
    expense = db.session.get(Expense, expense_id)
    if not expense:
        abort(404, description="Expense not found")

    json_data = request.get_json(silent=True)
    if not json_data:
        abort(400, description="Request body is required")

    try:
        data = expense_schema.load(json_data)
    except ValidationError as err:
        logger.info(f"Expense update validation failed: {err.messages}")
        abort(400, description={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Validation failed",
                "details": err.messages,
            }
        })

    expense.amount = data["amount"]
    expense.description = data["description"]
    expense.category_id = data["category_id"]
    expense.date = data["date"]
    db.session.commit()
    logger.info(f"Updated expense {expense_id}: {expense.description}")
    return jsonify(expense_schema.dump(expense)), 200


@expenses_bp.route("/expenses/<int:expense_id>", methods=["DELETE"])
def delete_expense(expense_id: int):
    """Delete an expense."""
    expense = db.session.get(Expense, expense_id)
    if not expense:
        abort(404, description="Expense not found")

    db.session.delete(expense)
    db.session.commit()
    logger.info(f"Deleted expense {expense_id}")
    return jsonify({"message": "Expense deleted"}), 200


@expenses_bp.route("/expenses/all", methods=["DELETE"])
def delete_all_expenses():
    """Delete all expenses."""
    count = Expense.query.count()
    Expense.query.delete()
    db.session.commit()
    logger.info(f"Deleted all expenses ({count} total)")
    return jsonify({"message": "All expenses deleted", "count": count}), 200


@expenses_bp.route("/expenses/summary", methods=["GET"])
def expense_summary():
    """Return monthly expense summary grouped by category."""
    month_param = request.args.get("month")
    if not month_param:
        abort(400, description="month parameter is required (format: YYYY-MM)")

    try:
        year, month = month_param.split("-")
        year, month = int(year), int(month)
        if month < 1 or month > 12:
            raise ValueError
    except (ValueError, AttributeError):
        abort(400, description="Invalid month format. Use YYYY-MM.")

    start_date = datetime(year, month, 1).date()
    if month == 12:
        end_date = datetime(year + 1, 1, 1).date()
    else:
        end_date = datetime(year, month + 1, 1).date()

    results = (
        db.session.query(
            Category.id,
            Category.name,
            Category.color,
            func.sum(Expense.amount).label("total"),
            func.count(Expense.id).label("count"),
        )
        .join(Expense, Expense.category_id == Category.id)
        .filter(Expense.date >= start_date, Expense.date < end_date)
        .group_by(Category.id)
        .all()
    )

    total = sum(float(r.total) for r in results)
    categories = [
        {
            "category_id": r.id,
            "category_name": r.name,
            "color": r.color,
            "total": float(r.total),
            "count": r.count,
        }
        for r in results
    ]

    return jsonify({
        "month": month_param,
        "total": total,
        "categories": categories,
    }), 200
