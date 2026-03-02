import { useState, useMemo } from 'react';
import CategoryBadge from './CategoryBadge';
import './ExpenseList.css';

const ExpenseList = ({ expenses, loading, onEdit, onDelete, onClearAll }) => {
    const [confirmId, setConfirmId] = useState(null);
    const [deleting, setDeleting] = useState(false);
    const [sortColumn, setSortColumn] = useState('date');
    const [sortDirection, setSortDirection] = useState('desc');

    const handleSort = (column) => {
        if (sortColumn === column) {
            setSortDirection((d) => (d === 'asc' ? 'desc' : 'asc'));
        } else {
            setSortColumn(column);
            setSortDirection(column === 'date' ? 'desc' : 'desc');
        }
    };

    const sortedExpenses = useMemo(() => {
        const sorted = [...expenses].sort((a, b) => {
            if (sortColumn === 'date') {
                return a.date.localeCompare(b.date);
            }
            return a.amount - b.amount;
        });
        if (sortDirection === 'desc') sorted.reverse();
        return sorted;
    }, [expenses, sortColumn, sortDirection]);

    const getSortArrow = (column) => {
        if (sortColumn !== column) return null;
        return sortDirection === 'asc' ? ' ▲' : ' ▼';
    };

    const handleDeleteClick = (id) => {
        setConfirmId(id);
    };

    const handleConfirmDelete = async (id) => {
        setDeleting(true);
        try {
            await onDelete(id);
        } finally {
            setDeleting(false);
            setConfirmId(null);
        }
    };

    const handleCancelDelete = () => {
        setConfirmId(null);
    };

    const formatCurrency = (amount) => {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: 'USD',
        }).format(amount);
    };

    const formatDate = (dateStr) => {
        return new Date(dateStr + 'T00:00:00').toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
        });
    };

    if (loading) {
        return (
            <div className="expense-list-loading" id="expenses-loading">
                <div className="spinner" />
                <span>Loading expenses...</span>
            </div>
        );
    }

    if (expenses.length === 0) {
        return (
            <div className="expense-list-empty" id="expenses-empty">
                <span className="empty-icon">📋</span>
                <p>No expenses yet</p>
                <p className="empty-hint">Add your first expense using the form above</p>
            </div>
        );
    }

    return (
        <div className="expense-list-wrapper" id="expense-list">
            <table className="expense-table">
                <thead>
                    <tr>
                        <th
                            className="sortable-header"
                            onClick={() => handleSort('date')}
                            id="sort-by-date"
                        >
                            Date{getSortArrow('date')}
                        </th>
                        <th>Description</th>
                        <th>Category</th>
                        <th
                            className="text-right sortable-header"
                            onClick={() => handleSort('amount')}
                            id="sort-by-amount"
                        >
                            Amount{getSortArrow('amount')}
                        </th>
                        <th className="text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {sortedExpenses.map((expense) => (
                        <tr key={expense.id} id={`expense-row-${expense.id}`}>
                            <td className="date-cell">{formatDate(expense.date)}</td>
                            <td className="desc-cell">{expense.description}</td>
                            <td>
                                {expense.category && (
                                    <CategoryBadge
                                        name={expense.category.name}
                                        color={expense.category.color}
                                    />
                                )}
                            </td>
                            <td className="amount-cell text-right">
                                {formatCurrency(expense.amount)}
                            </td>
                            <td className="actions-cell text-right">
                                {confirmId === expense.id ? (
                                    <div className="confirm-actions">
                                        <span className="confirm-text">Delete?</span>
                                        <button
                                            className="btn-icon btn-confirm-yes"
                                            onClick={() => handleConfirmDelete(expense.id)}
                                            disabled={deleting}
                                            id={`confirm-delete-${expense.id}`}
                                        >
                                            ✓
                                        </button>
                                        <button
                                            className="btn-icon btn-confirm-no"
                                            onClick={handleCancelDelete}
                                            id={`cancel-delete-${expense.id}`}
                                        >
                                            ✕
                                        </button>
                                    </div>
                                ) : (
                                    <div className="row-actions">
                                        <button
                                            className="btn-icon btn-edit"
                                            onClick={() => onEdit(expense)}
                                            title="Edit"
                                            id={`edit-expense-${expense.id}`}
                                        >
                                            ✏️
                                        </button>
                                        <button
                                            className="btn-icon btn-delete"
                                            onClick={() => handleDeleteClick(expense.id)}
                                            title="Delete"
                                            id={`delete-expense-${expense.id}`}
                                        >
                                            🗑️
                                        </button>
                                    </div>
                                )}
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
            <div className="clear-all-wrapper">
                <button
                    className="btn-clear-all"
                    onClick={onClearAll}
                    id="clear-all-expenses"
                >
                    🗑️ Clear All Expenses
                </button>
            </div>
        </div>
    );
};

export default ExpenseList;

