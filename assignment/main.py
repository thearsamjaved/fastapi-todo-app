from assignment.database import engine
from fastapi import FastAPI
from assignment import model
from assignment import auth


app=FastAPI()

model.Base.metadata.create_all(bind=engine)

app.include_router(auth.router)