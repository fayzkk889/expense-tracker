import { useState } from 'react';
import { expenseSchema } from '../validation/schemas';
import { getLocalDate } from '../utils/date';
import './ExpenseForm.css';

const ExpenseForm = ({ categories, onSubmit, editingExpense, onCancelEdit }) => {
    const [formData, setFormData] = useState(
        editingExpense
            ? {
                amount: String(editingExpense.amount),
                description: editingExpense.description,
                category_id: String(editingExpense.category_id),
                date: editingExpense.date,
            }
            : { amount: '', description: '', category_id: '', date: getLocalDate() }
    );
    const [errors, setErrors] = useState({});
    const [submitting, setSubmitting] = useState(false);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData((prev) => ({ ...prev, [name]: value }));
        setErrors((prev) => ({ ...prev, [name]: undefined }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setErrors({});

        const parsed = expenseSchema.safeParse({
            amount: parseFloat(formData.amount),
            description: formData.description,
            category_id: parseInt(formData.category_id, 10),
            date: formData.date,
        });

        if (!parsed.success) {
            const fieldErrors = {};

            parsed.error.issues.forEach((issue) => {
                const field = issue.path[0];
                if (!fieldErrors[field]) fieldErrors[field] = [];
                fieldErrors[field].push(issue.message);
            });
            setErrors(fieldErrors);
            return;
        }

        setSubmitting(true);
        try {
            await onSubmit(parsed.data);
            if (!editingExpense) {
                setFormData({ amount: '', description: '', category_id: '', date: getLocalDate() });
            }
        } catch (err) {
            if (err.details) {
                setErrors(err.details);
            } else {
                setErrors({ _form: [err.message || 'Failed to save expense'] });
            }
        } finally {
            setSubmitting(false);
        }
    };

    return (
        <form className="expense-form" onSubmit={handleSubmit} id="expense-form">
            <h3 className="expense-form-title">
                {editingExpense ? 'Edit Expense' : 'Add Expense'}
            </h3>

            {errors._form && (
                <div className="form-error-global">{errors._form[0]}</div>
            )}

            <div className="form-row">
                <div className="form-group">
                    <label htmlFor="expense-amount">Amount ($)</label>
                    <input
                        id="expense-amount"
                        type="number"
                        name="amount"
                        step="0.01"
                        min="0.01"
                        value={formData.amount}
                        onChange={handleChange}
                        placeholder="0.00"
                        className={errors.amount ? 'input-error' : ''}
                    />
                    {errors.amount && (
                        <span className="field-error">{errors.amount[0]}</span>
                    )}
                </div>

                <div className="form-group">
                    <label htmlFor="expense-date">Date</label>
                    <input
                        id="expense-date"
                        type="date"
                        name="date"
                        value={formData.date}
                        onChange={handleChange}
                        max={getLocalDate()}
                        className={errors.date ? 'input-error' : ''}
                    />
                    {errors.date && (
                        <span className="field-error">{errors.date[0]}</span>
                    )}
                </div>
            </div>

            <div className="form-group">
                <label htmlFor="expense-description">Description</label>
                <input
                    id="expense-description"
                    type="text"
                    name="description"
                    value={formData.description}
                    onChange={handleChange}
                    placeholder="What did you spend on?"
                    maxLength={200}
                    className={errors.description ? 'input-error' : ''}
                />
                {errors.description && (
                    <span className="field-error">{errors.description[0]}</span>
                )}
            </div>

            <div className="form-group">
                <label htmlFor="expense-category">Category</label>
                <select
                    id="expense-category"
                    name="category_id"
                    value={formData.category_id}
                    onChange={handleChange}
                    className={errors.category_id ? 'input-error' : ''}
                >
                    <option value="">Select a category</option>
                    {categories.map((cat) => (
                        <option key={cat.id} value={cat.id}>
                            {cat.name}
                        </option>
                    ))}
                </select>
                {errors.category_id && (
                    <span className="field-error">{errors.category_id[0]}</span>
                )}
            </div>

            <div className="form-actions">
                <button
                    type="submit"
                    className="btn btn-primary"
                    disabled={submitting}
                    id="expense-submit-btn"
                >
                    {submitting
                        ? 'Saving...'
                        : editingExpense
                            ? 'Update Expense'
                            : 'Add Expense'}
                </button>
                {editingExpense && (
                    <button
                        type="button"
                        className="btn btn-secondary"
                        onClick={onCancelEdit}
                        id="expense-cancel-btn"
                    >
                        Cancel
                    </button>
                )}
            </div>
        </form>
    );
};

export default ExpenseForm;
