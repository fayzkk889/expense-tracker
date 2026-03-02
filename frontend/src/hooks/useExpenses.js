import { useState, useEffect, useCallback } from 'react';
import {
    getExpenses,
    createExpense,
    updateExpense,
    deleteExpense,
    clearAllExpenses,
    getExpenseSummary,
} from '../api/client';

const useExpenses = () => {
    const [expenses, setExpenses] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    const fetchExpenses = useCallback(async (params = {}) => {
        setLoading(true);
        setError(null);
        try {
            const data = await getExpenses(params);
            setExpenses(data);
        } catch (err) {
            setError(err.message || 'Failed to load expenses');
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        fetchExpenses();
    }, [fetchExpenses]);

    const addExpense = useCallback(async (expenseData) => {
        const created = await createExpense(expenseData);
        setExpenses((prev) => [created, ...prev]);
        return created;
    }, []);

    const editExpense = useCallback(async (id, expenseData) => {
        const updated = await updateExpense(id, expenseData);
        setExpenses((prev) => prev.map((e) => (e.id === id ? updated : e)));
        return updated;
    }, []);

    const removeExpense = useCallback(async (id) => {
        await deleteExpense(id);
        setExpenses((prev) => prev.filter((e) => e.id !== id));
    }, []);

    const fetchSummary = useCallback(async (month) => {
        return await getExpenseSummary(month);
    }, []);

    return {
        expenses,
        loading,
        error,
        fetchExpenses,
        addExpense,
        editExpense,
        removeExpense,
        fetchSummary,
        clearAll: useCallback(async () => {
            const result = await clearAllExpenses();
            setExpenses([]);
            return result;
        }, []),
    };
};

export default useExpenses;
