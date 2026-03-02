import { useState, useEffect, useCallback } from 'react';
import { getCategories, createCategory, deleteCategory } from '../api/client';

const useCategories = () => {
    const [categories, setCategories] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    const fetchCategories = useCallback(async () => {
        setLoading(true);
        setError(null);
        try {
            const data = await getCategories();
            setCategories(data);
        } catch (err) {
            setError(err.message || 'Failed to load categories');
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        fetchCategories();
    }, [fetchCategories]);

    const addCategory = useCallback(async (categoryData) => {
        const created = await createCategory(categoryData);
        setCategories((prev) => [...prev, created]);
        return created;
    }, []);

    const removeCategory = useCallback(async (id) => {
        await deleteCategory(id);
        setCategories((prev) => prev.filter((c) => c.id !== id));
    }, []);

    return { categories, loading, error, fetchCategories, addCategory, removeCategory };
};

export default useCategories;
