from todo_app.routers import admin
from fastapi import FastAPI
from todo_app.database import engine
import todo_app.models as models
from todo_app.routers import auth
from fastapi import status
from todo_app.routers import todos

app=FastAPI()

@app.get('/healthy',status_code=status.HTTP_200_OK)
def health_check():
    return {'status':'Working Correctly'}

models.Base.metadata.create_all(bind=engine)

app.include_router(admin.router)
app.include_router(auth.router)
app.include_router(todos.router)
