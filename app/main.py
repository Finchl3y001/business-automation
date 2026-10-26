from fastapi import FastAPI

from .database import lifespan
from .routers import memberships, organizations, users, auth

app = FastAPI(lifespan=lifespan, title="Business Automation API")

app.include_router(users.router)
app.include_router(organizations.router)
app.include_router(memberships.router)
app.include_router(auth.router)

#Disabled to prevent displaying in the API docs
#app.include_router(admin.router)

@app.get("/")
def root():
    return {"Message": "Welcome to the Business Automation API"}