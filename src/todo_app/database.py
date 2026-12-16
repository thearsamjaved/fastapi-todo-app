from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base
from todo_app.config import DATABASE_URL

# pool_pre_ping replaces connections that the database server closed while idle.
# pool_recycle renews connections before Azure SQL's gateway drops idle ones (after about 30 minutes).
engine=create_engine(DATABASE_URL,pool_pre_ping=True,pool_recycle=1800)

sessionLocal=sessionmaker(bind=engine,autoflush=True,expire_on_commit=False)

Base=declarative_base()
