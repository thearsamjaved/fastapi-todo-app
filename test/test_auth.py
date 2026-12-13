from psycopg.client_cursor import ClientCursorMixin
import email
from todo_app.utils.utils import password_context
import uuid
from .conftest import client,test_db_session
import pytest
from todo_app.models import User
from todo_app.utils.utils import get_current_user
from todo_app.main import app

@pytest.fixture
def test_user(test_db_session):
    user=User(
        email='arsamjavid@gmail.com',
        full_name='Test User',
        username='testuser',
        hashed_password=password_context.hash('testpassword'),
        is_active=True,
        role='user',
        phone_number='923023377015'
    )
    test_db_session.add(user)
    test_db_session.commit()
    test_db_session.refresh(user)
    return user

@pytest.mark.anyio
async def test_user_token(client, test_db_session,test_user):
    user_payload={'email':'arsamjavid@gmail.com','password':'testpassword'}
    response=await client.post('/auth/token',json=user_payload)
    assert response.status_code==200
    data=response.json()
    assert 'access_token' in data
    assert data['token_type']=='bearer'

@pytest.mark.anyio
async def test_user_token_no_user(client,test_db_session):
    user_payload={'email':'arsamjavid@gmail.com','password':'testpassword'}

    response=await client.post('/auth/token',json=user_payload)
    assert response.status_code==401

@pytest.mark.anyio
async def test_user_signup(client,test_db_session):
    signup_payload={
        "email": "example@example.com",
        "username": "example1",
        "hashedPassword": "examplepassword",
        "fullName": "Example Account",
        "isActive": False,
        "phoneNumber": "03023377015"
    }
    response=await client.post('/auth/signup',json=signup_payload)
    assert response.status_code==200
    data=response.json()
    assert data['message']=='user created successfull'
    assert data['user']==f'{signup_payload.get('fullName')},{signup_payload.get('email')}'
    user_in_db=test_db_session.query(User).filter(User.email==signup_payload.get('email')).first()
    assert user_in_db is not None
    assert user_in_db.full_name==signup_payload.get('fullName')
    assert user_in_db.email ==signup_payload.get('email')
    assert password_context.verify(hash=user_in_db.hashed_password,password=signup_payload.get('hashedPassword'))


    
@pytest.mark.anyio
async def test_user_invalid_signup(client,test_db_session):
    signup_payload={
        "email": "example@example.com",
        "username": "example1",
        "hashedPassword": "examplepassword",
    }
    response=await client.post('/auth/signup',json=signup_payload)
    assert response.status_code==422


@pytest.mark.anyio
async def test_update_password(client,test_db_session,test_user):
    app.dependency_overrides[get_current_user]=lambda: {'username':'testuser','id':1,'role':'user'}
    update_payload={
        "currentPassword": "testpassword",
        "newPassword": "examplepassword"
    }
    response=await client.put('/auth/update_password',json=update_payload)
    assert response.status_code==200
    user_in_db=test_db_session.query(User).filter(User.id==1).first()
    test_db_session.refresh(user_in_db)
    assert user_in_db is not None
    assert password_context.verify(hash=user_in_db.hashed_password,password=update_payload.get('newPassword'))

@pytest.mark.anyio
async def test_update_password_invalid(client,test_db_session,test_user):
    app.dependency_overrides[get_current_user]=lambda: {'username':'testuser','id':1,'role':'user'}
    update_payload={
        "currentPassword": "testzxpassword",
        "newPassword": "examplepassword"
    }
    response=await client.put('/auth/update_password',json=update_payload)
    assert response.status_code==401

    
