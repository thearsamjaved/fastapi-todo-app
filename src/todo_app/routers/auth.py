from sqlalchemy import select
from typing_extensions import Optional
from datetime import datetime, timedelta,timezone
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from fastapi import Depends
from sqlalchemy.orm import Session
from todo_app.database import sessionLocal
from todo_app.models import User
from pwdlib.hashers.argon2 import Argon2Hasher
from fastapi import status,APIRouter
from pydantic import BaseModel,EmailStr,Field, ConfigDict,AfterValidator
from pydantic.alias_generators import to_camel
from typing import Annotated
from fastapi import Path
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm
from ..utils.utils import db_dependency,user_dependency,hash_password,ACCESS_TOKEN_EXPIRE_MINUTES,JWT_SECRET,ALGORITHM,password_context
import jwt

class CreateUserRequest(BaseModel):
    model_config=ConfigDict(extra='forbid',alias_generator=to_camel,frozen=True)
    email:Annotated[EmailStr,Field(max_length=50)]
    username:Annotated[str,Field(max_length=50)]
    hashed_password:Annotated[str,Field(min_length=8,max_length=256),AfterValidator(hash_password)]
    full_name:Annotated[str,Field(max_length=50)]
    is_active:Annotated[bool,Field()]
    phone_number:Annotated[Optional[str],Field(max_length=20,default=None)]

class UpdatePasswordRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', alias_generator=to_camel, frozen=True)

    current_password:Annotated[str,Field(max_length=20,min_length=8)]
    new_password:Annotated[str,Field(max_length=20,min_length=8)]

class UpdatePhoneNumberRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', alias_generator=to_camel, frozen=True)
    phone_number: Annotated[
        str,
        Field(
            min_length=7,
            max_length=15,
            pattern=r"^\+?[0-9]{7,15}$",
            examples=["+12345678901"]
        )
    ]

def create_access_toekn(data:dict,expiry_delta:Optional[timedelta]=None):
    to_encode=data.copy()
    expire=datetime.now(timezone.utc)+(expiry_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({'exp':expire})
    return jwt.encode(to_encode,JWT_SECRET,algorithm=ALGORITHM)

class LoginRequest(BaseModel):
    email:EmailStr
    password: Annotated[str,Field(min_length=8,max_length=256)]



router=APIRouter(
    prefix='/auth',
    tags=['auth']
)


# ===========================--- Get All Users EndPoint -------------------------------

# @router.get('/get_all_users')
# async def getAllUser(db:db_dependency):
#     return db.query(User).all()

# ------------------------------- Login Endpoint ----------------------------------

@router.post('/token')
async def loginUser(db:db_dependency,login_request:LoginRequest): # You can use raw jason too here, that will be send via header application/json while Oauth2form request will be sent via x-www header
    user=db.query(User).filter(User.email==login_request.email).first()
    if user:
        if password_context.verify(password=login_request.password,hash=user.hashed_password):
            token_data={'iss':'127.0.0.1','sub':user.username,'id':user.id,'127.0.0.1/role':user.role}
            token=create_access_toekn(data=token_data,expiry_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
            return {'access_token':token,'token_type':'bearer'}
        else:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED,detail='Username or Passwrod does not match')
    else:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,detail='Username of password does not match')

# ----------------------------- SignUp Endpoint ---------------------------------------

@router.post('/signup',status_code=status.HTTP_200_OK)
async def   authantication(db:db_dependency,create_user_request:CreateUserRequest):
    create_user_model=User(**create_user_request.model_dump())
    db.add(create_user_model)
    try:
        db.commit()
        db.refresh(create_user_model)
    except IntegrityError as e:
        db.rollback()
        err_mes=str(e.orig).lower()
        if 'duplicate' in err_mes or 'unique constraint' in err_mes:
            raise HTTPException(status.HTTP_409_CONFLICT,detail='The username or email already exist in db')
        else:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail='Database integrity validation failed')
    return {'message':'user created successfull', 'user':f'{create_user_model.full_name},{create_user_model.email}'}

@router.put('/update_phone_number',status_code=status.HTTP_200_OK)
async def update_phone_number(user:user_dependency,db:db_dependency,phone_number:UpdatePhoneNumberRequest):
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,detail={'message':'You are not authroized to perform this action'})
    user_model=db.scalar(select(User).where(user.get('id')==User.id))
    user_model.phone_number=phone_number.phone_number
    db.add(user_model)
    try:
        db.commit()
        db.refresh(user_model)
    except IntegrityError as e:
        db.rollback()
        error_message=str(e.orig)
        raise HTTPException(status.HTTP_501_NOT_IMPLEMENTED,detail={'message':error_message})
    return {'message':'Phone Number Updated Successfully'}


@router.put('/update_password')
async def update_password(user:user_dependency,db:db_dependency,update_password_request:UpdatePasswordRequest):
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,detail={'message':'You are not authorized for this action'})

    user_model=db.scalars(select(User).where(user.get('id')==User.id)).first()

    if not password_context.verify(hash=user_model.hashed_password,password=update_password_request.current_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,detail={'message':'Old Password is wrong'})

    user_model.hashed_password=password_context.hash(update_password_request.new_password)

    db.add(user_model)
    try:
        db.commit()
        db.refresh(user_model)
    except IntegrityError as e:
        db.rollback()
        error_message=str(e.orig)
        raise HTTPException(status.HTTP_501_NOT_IMPLEMENTED,detail={'message':'Internal Server Error'})
    return {'message':'Password Changed Successfully'}
