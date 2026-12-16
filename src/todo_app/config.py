"""All settings come from environment variables.

They are read from the .env file in the project root, both locally and on the VM.
Variables already set in the environment win over .env.
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import URL, make_url

load_dotenv(Path(__file__).resolve().parents[2] / '.env')

# DB_TYPE picks the database. Each has its SQLAlchemy driver and default port.
DATABASES = {
    'postgresql': ('postgresql+psycopg', 5432),
    'mssql': ('mssql+mssqlpython', 1433),  # Azure SQL Database and SQL Server
}


def _read(name: str) -> str | None:
    return os.getenv(name, '').strip() or None


def _required(name: str) -> str:
    value = _read(name)
    if value is None:
        raise RuntimeError(f'Environment variable {name} is not set')
    return value


def get_database_url() -> URL:
    """Use DATABASE_URL, with any DB_* variable that is set replacing that part of it."""
    database_url = _read('DATABASE_URL')
    if database_url:
        # SQLAlchemy does not accept the short postgres:// form.
        if database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)
        url = make_url(database_url)
    else:
        db_type = (_read('DB_TYPE') or 'postgresql').lower()
        if db_type not in DATABASES:
            raise RuntimeError(f'DB_TYPE must be one of: {", ".join(DATABASES)}')
        driver, port = DATABASES[db_type]
        url = URL.create(
            driver,
            host=_required('DB_HOST'),
            port=port,
            database=_required('DB_NAME'),
            username=_required('DB_USER'),
            # Not stripped: spaces can be part of a password.
            password=os.getenv('DB_PASSWORD') or _required('DB_PASSWORD'),
        )
        if db_type == 'mssql':
            # Encrypt the connection and check the server's certificate, as Azure SQL requires.
            url = url.update_query_dict({'Encrypt': 'yes', 'TrustServerCertificate': 'no'})

    port = _read('DB_PORT')
    overrides = {
        'host': _read('DB_HOST'),
        'port': int(port) if port else None,
        'database': _read('DB_NAME'),
        'username': _read('DB_USER'),
        'password': os.getenv('DB_PASSWORD') or None,
    }
    url = url.set(**{key: value for key, value in overrides.items() if value is not None})

    sslmode = _read('DB_SSLMODE')
    return url.update_query_dict({'sslmode': sslmode}) if sslmode else url


DATABASE_URL = get_database_url()
JWT_SECRET = _required('JWT_SECRET')
