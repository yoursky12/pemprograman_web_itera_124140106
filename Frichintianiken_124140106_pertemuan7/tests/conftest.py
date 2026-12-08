import os
import alembic.command
import alembic.config
import pytest
import transaction
import webtest
from pyramid.paster import get_appsettings
from sqlalchemy import event

from library_api import main
from library_api.models import get_engine, get_session_factory, get_tm_session
from library_api.models.meta import Base


def _enable_sqlite_foreign_keys(engine):
    """Aktifkan enforcement FOREIGN KEY di SQLite agar setara dengan PostgreSQL."""
    if engine.dialect.name == 'sqlite':
        @event.listens_for(engine, 'connect')
        def set_sqlite_pragma(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute('PRAGMA foreign_keys=ON')
            cursor.close()


@pytest.fixture(scope='session')
def ini_file():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, 'testing.ini')


@pytest.fixture(scope='session')
def app_settings(ini_file):
    return get_appsettings(ini_file, name='main')


@pytest.fixture(scope='session')
def dbengine(app_settings, ini_file):
    engine = get_engine(app_settings)
    _enable_sqlite_foreign_keys(engine)

    alembic_cfg = alembic.config.Config(ini_file)
    alembic.command.downgrade(alembic_cfg, 'base')
    alembic.command.upgrade(alembic_cfg, 'head')

    yield engine

    alembic.command.downgrade(alembic_cfg, 'base')
    engine.dispose()

    sqlite_path = os.path.join(
        os.path.dirname(ini_file), 'testing.sqlite'
    )
    if os.path.exists(sqlite_path):
        try:
            os.remove(sqlite_path)
        except OSError:
            pass


@pytest.fixture
def dbsession(dbengine):
    """Session terisolasi per test dengan rollback otomatis setelah test selesai."""
    connection = dbengine.connect()
    outer_tx = connection.begin()
    session_factory = get_session_factory(connection)
    tm = transaction.TransactionManager(explicit=True)
    tm.begin()
    session = get_tm_session(session_factory, tm)

    yield session

    tm.abort()
    session.close()
    outer_tx.rollback()
    connection.close()


@pytest.fixture
def testapp(app_settings, dbengine, ini_file):
    """WebTest client untuk menguji endpoint REST API secara end-to-end."""
    # Bersihkan seluruh tabel sebelum tiap test agar state selalu bersih
    with dbengine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(table.delete())

    settings = dict(app_settings)
    settings['dbengine'] = dbengine
    app = main({'__file__': ini_file}, **settings)
    return webtest.TestApp(app)
