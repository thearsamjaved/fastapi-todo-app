from sqlalchemy import select
from pydantic.alias_generators import to_camel
from pydantic import ConfigDict
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from assignment.model import User
from fastapi import status
from fastapi import Depends
from sqlalchemy.orm import Session
from assignment.database import sessionLocal
from pydantic import AfterValidator
from typing import Annotated
from pydantic import BaseModel
from fastapi import APIRouter
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

argon2_hasher=Argon2Hasher(time_cost=4,memory_cost=16384,parallelism=4)

password_context=PasswordHash(hashers=[argon2_hasher])

def pwd_hash(v:str):
    return password_context.hash(v)



router=APIRouter(
    prefix='/auth',
    tags=['auth']
)

class UserRequest(BaseModel):
    model_config=ConfigDict(extra='ignore',frozen=True,alias_generator=to_camel)
    email:str
    full_name:str
    password:Annotated[str,AfterValidator(pwd_hash)]

def get_db():
    db=sessionLocal()
    try:
        yield db
    finally:
        db.close


db_dependency=Annotated[Session,Depends(get_db)]


@router.post('/',status_code=status.HTTP_201_CREATED)
async def create_user(db:db_dependency,user:UserRequest):
    user_request=User(**user.model_dump())
    db.add(user_request)
    try:
        db.commit()
        db.refresh(user_request)
    except IntegrityError as e:
        db.rollback()
        error_msg=str(e.orig).lower()
        if 'duplicate' in error_msg or 'unique constraint' in error_msg:
            raise HTTPException(status.HTTP_409_CONFLICT,detail={'message':'Email Or Username already exist'})
        else:
            raise HTTPException(status.HTTP_400_BAD_REQUEST,detail={'message':'Request is not valid'})


    return {'message':'User added successfully','User':user_request}

@router.put('/update_password/{value}')
async def update_password(value:str,db:db_dependency,id:int):
    stmt=select(User).where(id==User.id)
    user=db.scalars(stmt).first()
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND,detail={'message':'User not found'})
    user.password=pwd_hash(value)
    db.add(user)
    db.commit()
    updated_user=db.refresh(user)
    return {'message':'user updated successfully','user':updated_user}

