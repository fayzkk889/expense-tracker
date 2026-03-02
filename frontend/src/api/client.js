import axios from 'axios';

const api = axios.create({
    baseURL: '/api',
    headers: { 'Content-Type': 'application/json' },
});

api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (!error.response) {
            return Promise.reject({
                code: 'NETWORK_ERROR',
                message: 'Unable to connect to server',
                details: {},
            });
        }

        const { status, data } = error.response;

        if (data?.error) {
            return Promise.reject(data.error);
        }

        const fallback = {
            400: { code: 'VALIDATION_ERROR', message: 'Invalid request' },
            404: { code: 'NOT_FOUND', message: 'Resource not found' },
            409: { code: 'CONFLICT', message: 'Conflict' },
            413: { code: 'VALIDATION_ERROR', message: 'Request too large' },
            500: { code: 'INTERNAL_ERROR', message: 'Something went wrong. Please try again.' },
        };

        return Promise.reject({
            ...(fallback[status] || { code: 'UNKNOWN', message: 'An error occurred' }),
            details: {},
        });
    }
);

export const getCategories = () => api.get('/categories').then((r) => r.data);
export const createCategory = (data) => api.post('/categories', data).then((r) => r.data);
export const deleteCategory = (id) => api.delete(`/categories/${id}`).then((r) => r.data);

export const getExpenses = (params = {}) => api.get('/expenses', { params }).then((r) => r.data);
export const getExpense = (id) => api.get(`/expenses/${id}`).then((r) => r.data);
export const createExpense = (data) => api.post('/expenses', data).then((r) => r.data);
export const updateExpense = (id, data) => api.put(`/expenses/${id}`, data).then((r) => r.data);
export const deleteExpense = (id) => api.delete(`/expenses/${id}`).then((r) => r.data);
export const clearAllExpenses = () => api.delete('/expenses/all').then((r) => r.data);
export const getExpenseSummary = (month) =>
    api.get('/expenses/summary', { params: { month } }).then((r) => r.data);

export default api;
