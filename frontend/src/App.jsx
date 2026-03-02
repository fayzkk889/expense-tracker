import { useState, useCallback, useMemo } from 'react';
import useCategories from './hooks/useCategories';
import useExpenses from './hooks/useExpenses';
import ErrorBanner from './components/ErrorBanner';
import ExpenseForm from './components/ExpenseForm';
import ExpenseList from './components/ExpenseList';
import Summary from './components/Summary';
import './App.css';

const App = () => {
  const {
    categories,
    loading: catLoading,
    error: catError,
  } = useCategories();

  const {
    expenses,
    loading: expLoading,
    error: expError,
    addExpense,
    editExpense,
    removeExpense,
    fetchExpenses,
    fetchSummary,
    clearAll,
  } = useExpenses();

  const [editingExpense, setEditingExpense] = useState(null);
  const [globalError, setGlobalError] = useState(null);
  const [summaryRefreshKey, setSummaryRefreshKey] = useState(0);

  const allTimeTotal = useMemo(() => {
    const total = expenses.reduce((sum, e) => sum + Number(e.amount), 0);
    return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(total);
  }, [expenses]);

  const handleSubmit = useCallback(
    async (data) => {
      try {
        if (editingExpense) {
          await editExpense(editingExpense.id, data);
          setEditingExpense(null);
        } else {
          await addExpense(data);
        }
        setGlobalError(null);
        setSummaryRefreshKey((k) => k + 1);
      } catch (err) {
        throw err;
      }
    },
    [editingExpense, editExpense, addExpense]
  );

  const handleEdit = useCallback((expense) => {
    setEditingExpense(expense);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, []);

  const handleDelete = useCallback(
    async (id) => {
      try {
        await removeExpense(id);
        setGlobalError(null);
        setSummaryRefreshKey((k) => k + 1);
      } catch (err) {
        setGlobalError(err.message || 'Failed to delete expense');
      }
    },
    [removeExpense]
  );

  const handleCancelEdit = useCallback(() => {
    setEditingExpense(null);
  }, []);

  const handleClearAll = useCallback(async () => {
    if (!window.confirm('Are you sure you want to delete ALL expenses? This cannot be undone.')) {
      return;
    }
    try {
      await clearAll();
      setGlobalError(null);
      setSummaryRefreshKey((k) => k + 1);
    } catch (err) {
      setGlobalError(err.message || 'Failed to clear expenses');
    }
  }, [clearAll]);

  const displayError = globalError || catError || expError;

  return (
    <div className="app-container">
      <header className="app-header" id="app-header">
        <div className="header-content">
          <h1 className="app-title">
            <span className="title-icon">💰</span>
            Expense Tracker
          </h1>
          <p className="app-subtitle">Track and manage your personal expenses</p>
        </div>
      </header>

      <main className="app-main">
        <ErrorBanner
          error={displayError}
          onDismiss={() => setGlobalError(null)}
        />

        <div className="all-time-stats" id="all-time-stats">
          <div className="all-time-stat">
            <span className="all-time-label">Total (All Time)</span>
            <span className="all-time-value">{allTimeTotal}</span>
          </div>
          <div className="all-time-stat">
            <span className="all-time-label">Expenses</span>
            <span className="all-time-value">{expenses.length}</span>
          </div>
        </div>

        <div className="app-layout">
          <div className="app-sidebar">
            <ExpenseForm
              categories={categories}
              onSubmit={handleSubmit}
              editingExpense={editingExpense}
              onCancelEdit={handleCancelEdit}
              key={editingExpense?.id || 'new'}
            />
            <Summary fetchSummary={fetchSummary} refreshKey={summaryRefreshKey} />
          </div>

          <div className="app-content">
            <div className="section-header">
              <h2 className="section-title">Recent Expenses</h2>
            </div>
            <ExpenseList
              expenses={expenses}
              loading={expLoading}
              onEdit={handleEdit}
              onDelete={handleDelete}
              onClearAll={handleClearAll}
            />
          </div>
        </div>
      </main>
    </div>
  );
};

export default App;
