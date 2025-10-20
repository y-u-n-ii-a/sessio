"""Session utils."""

from contextlib import contextmanager
from contextvars import ContextVar

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()
Session = sessionmaker(autocommit=False)
session_var = ContextVar("session")


class ContextWrapper:
    """Wrapper for context variables."""

    def __init__(self, var: ContextVar):
        """Init.

        :param var: Context variable.
        """
        self.var = var

    def __getattr__(self, item):
        """Get context variable value.

        :param item: Item.
        """
        _var = self.var.get()
        return getattr(_var, item)


class TokenContext:
    """Context manager to work with context variables."""

    def __init__(self, value):
        """Init.

        :param value: Value to set.
        """
        self.value = value
        self.token = None

    def __enter__(self):
        """Self session context variable."""
        self.token = session_var.set(self.value)

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Reset session variable."""
        session_var.reset(self.token)


db_session = ContextWrapper(session_var)


class DBConnection:
    """Context manager to work with database."""

    def __init__(self, config):
        """Init.

        :param config: App config.
        """
        self.url = (
            f"postgresql+psycopg2://{config['DB_USER']}:{config['DB_PASSWORD']}"
            f"@{config['DB_HOST']}:{config['DB_PORT']}/{config['DB_NAME']}"
        )
        self.token = None

    @contextmanager
    def connect(self):
        """Connect to a database and create session."""
        engine = create_engine(self.url)
        Session.configure(bind=engine)

        with Session() as session:
            with session.begin() as connection:
                with TokenContext(session):
                    yield connection
                Session.kw["bind"].dispose()
