
from pydantic import Field
from fastapi import APIRouter
from pydantic import BaseModel
from todo_app.models import ToDo
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from fastapi import Path
from fastapi import status
from typing import Annotated
from pydantic.alias_generators import to_camel
from pydantic import ConfigDict
from sqlalchemy import select
from ..utils.utils import db_dependency,user_dependency

router=APIRouter()


class ToDoRequest(BaseModel):
    model_config=ConfigDict(alias_generator=to_camel,extra='forbid')
        # id:Optional[Annotated[int,Field(gt=0)]]=None
    title:Annotated[str,Field(max_length=50)]
    discription:Annotated[str,Field(max_length=200)]
    priority:int
    completed:Annotated[bool,Field(default=False)]


@router.get('/',status_code=status.HTTP_200_OK)
async def read_all(db:db_dependency,user:user_dependency):
    if user is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,detail='You are not authorized')
    return db.query(ToDo).filter(user.get('id')==ToDo.owner_id).all()


@router.get('/todo/{id}',status_code=status.HTTP_200_OK)
async def read_todo_by_id(db:db_dependency,user:user_dependency, id:int=Path(gt=0,lt=512000)):

    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,detail='You are not authorized')

    new_item=db.query(ToDo).filter(ToDo.id==id).filter(user.get('id')==ToDo.owner_id).first()
    
    if new_item is not None:
        return new_item
    else:
        raise HTTPException(status.HTTP_404_NOT_FOUND,detail=f'Item With this id {id} does not exist')

@router.post('/create_todo',status_code=status.HTTP_201_CREATED)
async def create_todo(db:db_dependency,item:ToDoRequest,user:user_dependency):
    item_model=ToDo(**item.model_dump())
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,detail='You are not authorized to perform this action')
    item_model.owner_id=user.get('id')
    db.add(item_model)
    try:
        db.commit()
        db.refresh(item_model)
    except IntegrityError as e:
        db.rollback()
        err_mes=str(e.orig).lower()
        if 'duplicate' in err_mes or 'unique constraint' in err_mes:
            raise HTTPException(status.HTTP_409_CONFLICT,detail='The id already exist in db')
        else:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail='Database integrity validation failed')

    return {'message':'Item added successfully','item':item_model}

@router.put('/update_todo/{todo_id}',status_code=status.HTTP_200_OK)
async def update_to_do(db:db_dependency,item:ToDoRequest,user:user_dependency,todo_id:int=Path(gt=0)):
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,detail='You are not authorized')
    
    # pld way 

    # item_model=db.query(ToDo).filter(ToDo.id==todo_id).filter(user.get('id')==ToDo.owner_id).first()

    # New Way
    if user.get('role')=='admin':
        stmt=select(ToDo).where(ToDo.id==todo_id)
    else:
        stmt=select(ToDo).where(ToDo.id==todo_id,ToDo.owner_id==user.get('id'))    

    
    item_model=db.scalars(stmt).first()
    if item_model is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND,detail='There is no record against this id')
    else:
        item_model.completed=item.completed 
        item_model.title=item.title
        item_model.discription=item.discription
        item_model.priority=item.priority
        # item_model.owner_id=user.get('id')
    db.add(item_model)
    db.commit()
    db.refresh(item_model)
    return {'message':'Item updated successfully','item':item_model}


@router.delete('/delete_todo/{item_id}',status_code=status.HTTP_200_OK)
async def delete_item(user:user_dependency,db:db_dependency,item_id:int=Path(gt=0)):
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,detail='You are not authorized')
    
    else:
        if user.get('role')=='admin':
            stmt=select(ToDo).where(ToDo.id==item_id)
            item=db.scalars(stmt).first()
            if item is None:
                raise HTTPException(status.HTTP_404_NOT_FOUND,detail='item not found')
            db.delete(item)
            db.commit()

        else:
            stmt=select(ToDo).where(ToDo.id==item_id,ToDo.owner_id==user.get('id'))
            item=db.scalars(stmt).first()
            if item is None:
                raise HTTPException(status.HTTP_404_NOT_FOUND,detail='item not found')
            db.delete(item)
            db.commit()
    return {'message':'item deleted'}