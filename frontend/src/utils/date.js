/**
 * Returns today's date in YYYY-MM-DD format using local time (not UTC).
 * Avoids the timezone bug where toISOString() returns UTC date,
 * which can be off by 1 day in timezones ahead of UTC.
 */
export const getLocalDate = () => {
    const d = new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
};
