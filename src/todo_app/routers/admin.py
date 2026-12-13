from todo_app.models import User
from todo_app.models import ToDo
from fastapi import HTTPException
from fastapi import Path
from fastapi import status
from fastapi import APIRouter
from sqlalchemy import select
from sqlalchemy import delete
from ..utils.utils import db_dependency,user_dependency


router=APIRouter(
    prefix='/admin',
    tags=['admin']
)

@router.get('/users')
async def getAllUsers(db:db_dependency,user:user_dependency):
    if user is None or user.get('role') != 'admin':
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,detail={'message':'Youa re not authorized to perform this action'})
    
    stmt=select(User)
    return db.scalars(stmt).all()


@router.get('/all_tasks')
async def getAllTaks(db:db_dependency,user:user_dependency):
    if user is None or user.get('role') != 'admin':
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,detail={'message':'Youa re not authorized to perform this action'})
    
    stmt=select(ToDo)
    return db.scalars(stmt).all()

@router.delete('/delete/user/{user_id}')
async def delete_user(db:db_dependency,user:user_dependency,user_id:int=Path(gt=0)):
    if user is None or user.get('role') != 'admin':
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,detail={'message':'Youa re not authorized to perform this action'})

    stmt=select(User).where(user_id==User.id)
    user_model=db.scalars(stmt).first()

    if user_model is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND,detail={'message':'user does not exist in databse'})
    
    db.execute(delete(ToDo).where(user_id==ToDo.owner_id))
    
    db.delete(user_model)
    db.commit()

    return {'message':'user deleted along with all his todos'}


