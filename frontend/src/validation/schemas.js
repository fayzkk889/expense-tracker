import { z } from 'zod';

const today = new Date();
today.setHours(23, 59, 59, 999);

export const expenseSchema = z.object({
    amount: z
        .number({ invalid_type_error: 'Not a valid number' })
        .min(0.01, 'Must be greater than 0')
        .max(999999.99, 'Must be less than or equal to 999999.99'),
    description: z
        .string()
        .min(1, 'Description is required')
        .max(200, 'Length must be between 1 and 200')
        .transform((val) => val.trim())
        .refine((val) => val.length > 0, 'Description cannot be blank'),
    category_id: z
        .number({ invalid_type_error: 'Not a valid integer' })
        .int('Not a valid integer')
        .positive('Category is required'),
    date: z
        .string()
        .min(1, 'Date is required')
        .refine((val) => !isNaN(Date.parse(val)), 'Not a valid date')
        .refine((val) => {
            const d = new Date(val + 'T23:59:59');
            return d <= today;
        }, 'Date cannot be in the future'),
});

export const categorySchema = z.object({
    name: z
        .string()
        .min(1, 'Category name is required')
        .max(50, 'Name must be 50 characters or less')
        .transform((val) => val.trim())
        .refine((val) => val.length > 0, 'Category name cannot be blank'),
    color: z
        .string()
        .regex(/^#[0-9A-Fa-f]{6}$/, 'Must be a valid hex color')
        .optional()
        .default('#6B7280'),
});
