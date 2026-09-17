from fastapi import FastAPI
from .database import lifespan
from .routers import users, organizations

app = FastAPI(lifespan=lifespan, title="Business Automation API")

app.include_router(users.router)
app.include_router(organizations.router)

@app.get("/")
def root():
    return {"Message": "Welcome to the Business Automation API"}