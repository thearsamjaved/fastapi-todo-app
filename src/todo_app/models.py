from sqlalchemy import ForeignKey
from sqlalchemy import String
from todo_app.database import Base
# Old Way
# from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import Mapped,mapped_column

class User(Base):
    __tablename__='users'
    full_name:Mapped[str]=mapped_column(String(50))
    id:Mapped[int]=mapped_column(index=True,primary_key=True)
    # Lengths are needed for SQL Server, which cannot index or make unique a column of unlimited length
    email:Mapped[str]=mapped_column(String(50),unique=True)
    username:Mapped[str]=mapped_column(String(50),unique=True)
    hashed_password:Mapped[str]=mapped_column(String(255))
    is_active:Mapped[bool]
    role: Mapped[str]=mapped_column(String(20),default='user')
    phone_number:Mapped[str | None]=mapped_column(String(15),nullable=True,default=None)


class ToDo(Base):   
    __tablename__='todos'
# Old Way
    # id=Column(Integer,index=True,primary_key=True)
    # title=Column(String)
    # discription=Column(String)
    # priority=Column(Integer)
    # completed=Column(Boolean)
# New Way    
    id:Mapped[int]=mapped_column(index=True,primary_key=True)
    title:Mapped[str]=mapped_column(String(50))
    discription:Mapped[str]=mapped_column(String(200))
    priority:Mapped[int]
    completed:Mapped[bool]=mapped_column(default=False)
    owner_id:Mapped[int]=mapped_column(ForeignKey('users.id'))
    