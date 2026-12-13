from pwdlib.hashers.argon2 import Argon2Hasher
from fastapi.exceptions import HTTPException
from todo_app.config import JWT_SECRET
from todo_app.database import sessionLocal
from typing import Annotated
from fastapi import Depends
from sqlalchemy.orm import Session
import jwt
from fastapi import status
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from jwt.exceptions import InvalidTokenError

ALGORITHM='HS256'
ACCESS_TOKEN_EXPIRE_MINUTES=30
oauth_bearer=OAuth2PasswordBearer(tokenUrl='/auth/token')
argon2_haser=Argon2Hasher(memory_cost=16384,time_cost=3,parallelism=1)
password_context=PasswordHash(hashers=[argon2_haser])

def hash_password(password:str):
    return password_context.hash(password)

def get_db():
    db=sessionLocal()
    try:
        yield db
    finally:
        db.close()


async def get_current_user(token:Annotated[str,Depends(oauth_bearer)]):
    try:
        payload=jwt.decode(jwt=token,key=JWT_SECRET,algorithms=[ALGORITHM])
        username:str=payload.get('sub')
        user_id:str=payload.get('id')
        user_role=payload.get('127.0.0.1/role')
        if username is None or user_id is None:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail='Invalid Token')
        else:
            return {'username':username,'id':user_id,'role':user_role}
    except InvalidTokenError as e:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,detail='Invalid Token')


db_dependency=Annotated[Session,Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_current_user)]