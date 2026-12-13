from todo_app.main import app
import pytest
from fastapi import status
from todo_app.models import ToDo
from todo_app.utils.utils import get_current_user
@pytest.fixture
def test_todo(test_db_session):
        todo=ToDo(
            title='Test To Do',
            discription='Test Description',
            priority=1,
            completed=False,
            owner_id=1
        )

        test_db_session.add(todo)
        test_db_session.commit()
        test_db_session.refresh(todo)
        return todo

@pytest.mark.anyio
async def test_create_todo(client,test_db_session):
    payload={
        'title':'Test To Do',
        'discription':'Test Description',
        'priority':1,
        'completed':False,
    }
    response=await client.post('/create_todo',json=payload)
    assert response.status_code==status.HTTP_201_CREATED
    data=response.json()
    assert data['message']=="Item added successfully"
    assert data['item']['title']==payload.get('title')
    assert data['item']['discription']==payload.get('discription')
    assert data['item']['priority']==payload.get('priority')
    assert data['item']['completed']==payload.get('completed')
    assert data['item']['owner_id']==1


    created_id=data['item']['id']

    todo_in_db=test_db_session.query(ToDo).filter(ToDo.id==created_id).first()
    assert todo_in_db is not None
    assert todo_in_db.title==payload['title']
    assert todo_in_db.discription==payload['discription']
    assert todo_in_db.priority==payload['priority']
    assert todo_in_db.completed==payload['completed']
    assert todo_in_db.owner_id==1

@pytest.mark.anyio

async def test_unauthorized_creation(client):
    payload={
    'title':'Test To Do',
    'discription':'Test Description',
    'priority':1,
    'completed':False,
    }
    app.dependency_overrides[get_current_user]=lambda: None
    response=await client.post('/create_todo',json=payload)
    assert response.status_code==401

@pytest.mark.anyio
async def test_invalid_entity(client):
    payload={'title':'Test Invalid Entry'}
    response=await client.post('/create_todo',json=payload)
    assert response.status_code==422

@pytest.mark.anyio
async def test_read_all_todos_authorized(client,test_todo):
    response=await client.get('/')
    assert response.status_code==status.HTTP_200_OK
    data=response.json()
    assert isinstance(data,list)
    assert len(data)==1
    assert data[0]['title']==test_todo.title
    assert data[0]['discription']==test_todo.discription
    assert data[0]['priority']==test_todo.priority
    assert data[0]['completed']==test_todo.completed
    assert data[0]['owner_id']==test_todo.owner_id
    
@pytest.mark.anyio
async def test_read_todo_by_id(client,test_todo):
    response=await client.get(f'/todo/{test_todo.id}') # id was not intialially in todo which is added to database in test_todo it is added to obhect when db.refresh(todo) runs
    assert response.status_code==200
    data=response.json()
    assert data['id']==test_todo.id
    assert data['title']==test_todo.title
    assert data['discription']==test_todo.discription
    assert data['priority']==test_todo.priority
    assert data['completed']==test_todo.completed
    assert data['owner_id']==test_todo.owner_id

@pytest.mark.anyio
async def test_read_todo_by_id_unauthanticated(client,test_todo):
    app.dependency_overrides[get_current_user]=lambda: None
    response=await client.get(f'/todo/{test_todo.id}') # id was not intialially in todo which is added to database in test_todo it is added to obhect when db.refresh(todo) runs
    assert response.status_code==401
    app.dependency_overrides.clear()

@pytest.mark.anyio
async def test_todo_not_found(client):
    response=await client.get('/todo/99999')
    assert response.status_code==404
    data=response.json()
    assert data['detail']=='Item With this id 99999 does not exist'

@pytest.mark.anyio
async def test_update_todo(client,test_db_session,test_todo): # here test to has created a todo in database
    updated_todo={
    "title": "Test ToDo",
    "discription": "Updated Test Description",
    "priority": 3,
    "completed": False
    }
    response=await client.put(f'/update_todo/{test_todo.id}',json=updated_todo)
    assert response.status_code==200
    data=response.json()
    assert data['message']=='Item updated successfully'
    assert data['item']['title']==updated_todo['title']
    assert data['item']['discription']==updated_todo['discription']
    assert data['item']['priority']==updated_todo['priority']
    assert data['item']['completed']==updated_todo['completed']
    assert data['item']['owner_id']==test_todo.owner_id

    # it is done to refresh the object in database to check the updatd values otherwise it will show old in memory value and give error on assertions
    test_db_session.refresh(test_todo)

    todo_in_db=test_db_session.query(ToDo).filter(ToDo.id==test_todo.id).first()
    assert todo_in_db is not None
    assert todo_in_db.title==updated_todo['title']
    assert todo_in_db.discription==updated_todo['discription']
    assert todo_in_db.priority==updated_todo['priority']
    assert todo_in_db.completed==updated_todo['completed']
    assert todo_in_db.owner_id==test_todo.owner_id


@pytest.mark.anyio
async def test_update_todo_unauthorized(client,test_db_session,test_todo): # here test to has created a todo in database
    app.dependency_overrides[get_current_user]=lambda: None
    updated_todo={
    "title": "Test ToDo",
    "discription": "Updated Test Description",
    "priority": 3,
    "completed": False
    }
    response=await client.put(f'/update_todo/{test_todo.id}',json=updated_todo)
    assert response.status_code==401

@pytest.mark.anyio
async def test_update_todo_by_non_onwer_user(client,test_db_session,test_todo): # here test to has created a todo in database
    app.dependency_overrides[get_current_user]=lambda: {'username':'arsamjavid1','id':3,'role':'user'}

    updated_todo={
    "title": "Test ToDo",
    "discription": "Updated Test Description",
    "priority": 3,
    "completed": False
    }
    response=await client.put(f'/update_todo/{test_todo.id}',json=updated_todo)
    assert response.status_code==404

    test_db_session.refresh(test_todo)
    todo_in_db=test_db_session.query(ToDo).filter(ToDo.id==test_todo.id).first()
    assert todo_in_db is not None
    assert todo_in_db.title==test_todo.title
    assert todo_in_db.discription==test_todo.discription
    assert todo_in_db.priority==test_todo.priority
    assert todo_in_db.completed==test_todo.completed
    assert todo_in_db.owner_id==test_todo.owner_id

    app.dependency_overrides.clear()

@pytest.mark.anyio
async def test_update_todo_by_admin(client,test_db_session,test_todo): # here test to has created a todo in database
    
    app.dependency_overrides[get_current_user]=lambda: {'username':'arsamjavid1','id':3,'role':'admin'}

    updated_todo={
    "title": "Test ToDo",
    "discription": "Updated Test Description",
    "priority": 3,
    "completed": False
    }
    response=await client.put(f'/update_todo/{test_todo.id}',json=updated_todo)
    assert response.status_code==200
    data=response.json()
    assert data['message']=='Item updated successfully'
    assert data['item']['title']==updated_todo['title']
    assert data['item']['discription']==updated_todo['discription']
    assert data['item']['priority']==updated_todo['priority']
    assert data['item']['completed']==updated_todo['completed']
    assert data['item']['owner_id']==test_todo.owner_id

    # it is done to refresh the object in database to check the updatd values otherwise it will show old in memory value and give error on assertions
    test_db_session.refresh(test_todo)

    todo_in_db=test_db_session.query(ToDo).filter(ToDo.id==test_todo.id).first()
    assert todo_in_db is not None
    assert todo_in_db.title==updated_todo['title']
    assert todo_in_db.discription==updated_todo['discription']
    assert todo_in_db.priority==updated_todo['priority']
    assert todo_in_db.completed==updated_todo['completed']
    assert todo_in_db.owner_id==test_todo.owner_id
    app.dependency_overrides.clear()

@pytest.mark.anyio
async def test_update_todo_not_found_by_admin(client,test_db_session,test_todo):
    app.dependency_overrides[get_current_user]=lambda: {'username':'arsamjavid1','id':3,'role':'admin'}
    updated_todo={
    "title": "Test ToDo",
    "discription": "Updated Test Description",
    "priority": 3,
    "completed": False
    }
    response=await client.put('/update_todo/99999',json=updated_todo)
    assert response.status_code==404
    app.dependency_overrides.clear()

@pytest.mark.anyio
async def test_delete(client,test_db_session,test_todo):
    response=await client.delete(f'/delete_todo/{test_todo.id}')
    assert response.status_code==200
    data=response.json()
    assert data['message']=='item deleted'
    assert test_db_session.query(ToDo).filter(ToDo.id==test_todo.id).first() is None

@pytest.mark.anyio
async def test_delete_unauthorized(client,test_db_session,test_todo):
    app.dependency_overrides[get_current_user]=lambda: None
    response=await client.delete(f'/delete_todo/{test_todo.id}')
    assert response.status_code==401
    app.dependency_overrides.clear()

@pytest.mark.anyio
async def test_delete_by_admin(client,test_db_session,test_todo):
    app.dependency_overrides[get_current_user]=lambda: {'username':'arsamjavid1','id':3,'role':'admin'}
    response=await client.delete(f'/delete_todo/{test_todo.id}')
    assert response.status_code==200
    data=response.json()
    assert data['message']=='item deleted'
    assert test_db_session.query(ToDo).filter(ToDo.id==test_todo.id).first() is None
    app.dependency_overrides.clear()

@pytest.mark.anyio
async def test_delete_by_non_owner_user(client,test_db_session,test_todo):
    app.dependency_overrides[get_current_user]=lambda: {'username':'arsamjavid1','id':3,'role':'user'}
    response=await client.delete(f'/delete_todo/{test_todo.id}')
    assert response.status_code==404
    test_db_session.refresh(test_todo)

    assert test_db_session.query(ToDo).filter(ToDo.id==test_todo.id).first() is not None
    app.dependency_overrides.clear()

@pytest.mark.anyio
async def test_delete_not_found_by_admin(client,test_db_session,test_todo):
    app.dependency_overrides[get_current_user]=lambda: {'username':'arsamjavid1','id':3,'role':'admin'}
    response=await client.delete('/delete_todo/99999')
    assert response.status_code==404
    app.dependency_overrides.clear()
