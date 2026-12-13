from todo_app.models import User
from httpx2 import AsyncClient,ASGITransport
from todo_app.database import Base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from sqlalchemy import create_engine
from todo_app.main import app
import pytest
from todo_app.models import ToDo
from todo_app.utils.utils import get_db,get_current_user

TEST_DATBASE_URL='sqlite:///./test.db'

engine=create_engine(url=TEST_DATBASE_URL,connect_args={'check_same_thread':False},poolclass=StaticPool)

SessionLocalTest=sessionmaker(bind=engine,autoflush=False,expire_on_commit=False)



@pytest.fixture(autouse=True,scope='session')
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    
def overrite_get_db():
    db=SessionLocalTest()
    try:
        yield db
    finally:
        db.close()

def override_get_current_user():
    return {'username':'arsamjavid','id':1,'role':'user'}

@pytest.fixture
async def client():
    app.dependency_overrides[get_db]=overrite_get_db
    app.dependency_overrides[get_current_user]=override_get_current_user
    async with AsyncClient(transport= ASGITransport(app=app),base_url='http://127.0.0.1:8000')as ac:
        yield ac
    app.dependency_overrides.clear()

@pytest.fixture(scope='function')
def test_db_session():
    db=SessionLocalTest()
    try:
        yield db
    finally:
        db.query(ToDo).delete()
        db.query(User).delete()
        db.commit()
        db.close()