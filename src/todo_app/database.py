from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base
from todo_app.config import DATABASE_URL

# pool_pre_ping replaces connections that the database server closed while idle
engine=create_engine(DATABASE_URL,pool_pre_ping=True)

sessionLocal=sessionmaker(bind=engine,autoflush=True,expire_on_commit=False)

Base=declarative_base()
