from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base


database_url='sqlite:///assignment/assignment.db'
engine=create_engine(database_url,connect_args={'check_same_thread':False})
sessionLocal=sessionmaker(bind=engine,autoflush=True,expire_on_commit=False)
Base=declarative_base()