import './ErrorBanner.css';

const ErrorBanner = ({ error, onDismiss }) => {
    if (!error) return null;

    return (
        <div className="error-banner" role="alert" id="error-banner">
            <div className="error-banner-content">
                <span className="error-banner-icon">⚠</span>
                <p className="error-banner-message">{error}</p>
            </div>
            {onDismiss && (
                <button
                    className="error-banner-close"
                    onClick={onDismiss}
                    aria-label="Dismiss error"
                    id="error-dismiss-btn"
                >
                    ✕
                </button>
            )}
        </div>
    );
};

export default ErrorBanner;
