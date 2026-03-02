"""Shared test fixtures."""
import pytest

from app import create_app
from app.extensions import db as _db
from app.models.category import Category


@pytest.fixture
def app():
    """Create application for testing with in-memory SQLite."""
    app = create_app("testing")
    yield app


@pytest.fixture
def client(app):
    """Create a Flask test client."""
    return app.test_client()


@pytest.fixture
def init_db(app):
    """Provide a clean database for each test."""
    with app.app_context():
        _db.create_all()
        yield _db
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def seed_category(init_db):
    """Insert a single test category and return it."""
    cat = Category(name="Food", color="#EF4444")
    init_db.session.add(cat)
    init_db.session.commit()
    return cat
