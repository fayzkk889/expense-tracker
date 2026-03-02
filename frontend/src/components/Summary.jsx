import { useState, useEffect } from 'react';
import './Summary.css';

const Summary = ({ fetchSummary, refreshKey }) => {
    const [summary, setSummary] = useState(null);
    const [loading, setLoading] = useState(false);
    const [month, setMonth] = useState(() => {
        const now = new Date();
        return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`;
    });

    useEffect(() => {
        const loadSummary = async () => {
            setLoading(true);
            try {
                const data = await fetchSummary(month);
                setSummary(data);
            } catch {
                setSummary(null);
            } finally {
                setLoading(false);
            }
        };
        loadSummary();
    }, [month, fetchSummary, refreshKey]);

    const handleMonthChange = (e) => {
        const val = e.target.value;
        if (!val) {
            const now = new Date();
            setMonth(`${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`);
            return;
        }
        setMonth(val);
    };

    const formatCurrency = (amount) => {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: 'USD',
        }).format(amount);
    };

    return (
        <div className="summary-card" id="expense-summary">
            <div className="summary-header">
                <h3 className="summary-title">Monthly Summary</h3>
                <input
                    id="summary-month-picker"
                    type="month"
                    value={month}
                    onChange={handleMonthChange}
                    className="month-picker"
                    required
                    min="2020-01"
                />
            </div>

            {loading && <p className="summary-loading">Loading...</p>}

            {!loading && summary && (
                <>
                    <div className="summary-total">
                        <span className="total-label">Total Spent</span>
                        <span className="total-amount">{formatCurrency(summary.total)}</span>
                    </div>

                    {summary.categories.length === 0 ? (
                        <p className="summary-empty">No expenses this month</p>
                    ) : (
                        <div className="category-breakdown">
                            {summary.categories.map((cat) => (
                                <div key={cat.category_id} className="breakdown-row">
                                    <div className="breakdown-left">
                                        <span
                                            className="breakdown-dot"
                                            style={{ backgroundColor: cat.color }}
                                        />
                                        <span className="breakdown-name">{cat.category_name}</span>
                                        <span className="breakdown-count">({cat.count})</span>
                                    </div>
                                    <span className="breakdown-total">
                                        {formatCurrency(cat.total)}
                                    </span>
                                </div>
                            ))}
                        </div>
                    )}
                </>
            )}
        </div>
    );
};

export default Summary;
