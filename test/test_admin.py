from todo_app.models import ToDo
from todo_app.models import User
from todo_app.main import app
import pytest
import uuid
from .conftest import test_db_session
from todo_app.utils.utils import password_context,get_current_user
admin_user={'username':'arsamjavid','id':3,'role':'admin'}
@pytest.fixture
def test_user(test_db_session):
    user=User(
        email=f'{uuid.uuid4()}@email.com',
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

@pytest.fixture
def test_todo(test_db_session):
        todo=ToDo(
            title='Test To Do',
            discription='Test Description',
            priority=1,
            completed=False,
            owner_id=3
        )

        test_db_session.add(todo)
        test_db_session.commit()
        test_db_session.refresh(todo)
        return todo

@pytest.mark.anyio
async def test_read_all_todo_admin(client,test_todo):
    app.dependency_overrides[get_current_user]=lambda: admin_user
    response=await client.get('/admin/all_tasks')
    assert response.status_code==200
    data=response.json()
    assert len(data)==1

@pytest.mark.anyio
async def test_read_all_todo_non_admin(client,test_todo):
    app.dependency_overrides[get_current_user]=lambda: {'username':'arsamjavid1','id':19,'role':'user'}
    response=await client.get('/admin/all_tasks')
    assert response.status_code==401


@pytest.mark.anyio
async def test_read_all_user_admin(client,test_user):
    app.dependency_overrides[get_current_user]=lambda: admin_user
    response=await client.get('/admin/users')
    assert response.status_code==200
    data=response.json()
    assert len(data)==1

@pytest.mark.anyio
async def test_read_all_user_non_admin(client,test_user):
    app.dependency_overrides[get_current_user]=lambda: {'username':'arsamjavid1','id':19,'role':'user'}
    response=await client.get('/admin/users')
    assert response.status_code==401


@pytest.mark.anyio
async def test_delete_user_admin(client,test_db_session,test_user):
    app.dependency_overrides[get_current_user]=lambda: admin_user
    response=await client.delete(f'/admin/delete/user/{test_user.id}')
    assert response.status_code==200
    data=response.json()
    assert data['message']=='user deleted along with all his todos'
    assert test_db_session.query(User).filter(User.id==test_user.id).first() is None

@pytest.mark.anyio
async def test_delete_user_no_admin(client,test_db_session,test_user):
    app.dependency_overrides[get_current_user]=lambda: {'username':'arsamjavid1','id':19,'role':'user'}
    response=await client.delete(f'/admin/delete/user/{test_user.id}')
    assert response.status_code==401
    

