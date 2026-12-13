from assignment.database import Base
from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy import String



class User(Base):
    __tablename__='users'
    full_name:Mapped[str]=mapped_column(String(50))
    email:Mapped[str]=mapped_column(String(50),unique=True,index=True)
    password:Mapped[str]=mapped_column(String(50))
    id:Mapped[int]=mapped_column(primary_key=True)
