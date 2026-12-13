import pytest
from fastapi import status
from fastapi.testclient import TestClient
from src.todo_app.main import app
from httpx import AsyncClient, ASGITransport

def test_equal_or_not_equal():
    assert 3==3
    assert 2!=3

class Student:
    def __init__(self,name,age,year,major):
        self.name=name
        self.age=age
        self.year=year
        self.major=major


# Old Method 
# def test_person_inialization():
#     p=Student('John',18,1998,'Physics')
#     assert p.name=='John','First Name Should Be John'
#     assert p.age>16,'Age Should be Above 18'
#     assert p.year==1998
#     assert p.major=='Physics'

# better Mthod

@pytest.fixture
def default_student():
    return Student('John',18,1998,'Physics')

def test_person_inialization(default_student):
    assert default_student.name=='John','First Name Should Be John'
    assert default_student.age>16,'Age Should be Above 18'
    assert default_student.year==1998
    assert default_student.major=='Physics'

@pytest.fixture
def client():
    with TestClient(app) as test_cleint:
        yield test_cleint

def test_return_health_check(client):
    response=client.get('/healthy')
    assert response.status_code==status.HTTP_200_OK
    assert response.json()=={'status':'Working Correctly'}

# For Async
@pytest.mark.anyio
async def test_async_health_check_return():
    async with AsyncClient(transport=ASGITransport(app=app),base_url='http://127.0.0.1:8000') as ac:
        response=await ac.get("/healthy")
        assert response.status_code==200