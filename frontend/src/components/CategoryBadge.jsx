const CategoryBadge = ({ name, color }) => {
    return (
        <span
            className="category-badge"
            id={`category-badge-${name?.toLowerCase().replace(/\s+/g, '-')}`}
            style={{
                backgroundColor: `${color}20`,
                color: color,
                border: `1px solid ${color}40`,
                padding: '4px 10px',
                borderRadius: '12px',
                fontSize: '12px',
                fontWeight: 600,
                display: 'inline-block',
                whiteSpace: 'nowrap',
            }}
        >
            <span
                style={{
                    display: 'inline-block',
                    width: 8,
                    height: 8,
                    borderRadius: '50%',
                    backgroundColor: color,
                    marginRight: 6,
                }}
            />
            {name}
        </span>
    );
};

export default CategoryBadge;
