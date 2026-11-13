from fastapi import FastAPI
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler
from .routers.auth import limiter

from .database import lifespan
from .routers import memberships, organizations, users, auth, workflows

app = FastAPI(lifespan=lifespan, title="Business Automation API")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(users.router)
app.include_router(organizations.router)
app.include_router(memberships.router)
app.include_router(auth.router)
app.include_router(workflows.router)

#Disabled to prevent displaying in the API docs
#app.include_router(admin.router)

@app.get("/")
def root():
    return {"Message": "Welcome to the Business Automation API"}