from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app.models import User
from app.dependencies import require_admin
from app.config import SECRET_KEY
from app.routers import auth, shops, reviews, imports


from starlette.exceptions import HTTPException
from app.exceptions import access_error_handler

app = FastAPI(title="Shawarma Patrol")

app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY, max_age=60 * 60 * 24 * 7)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")
app.include_router(auth.router)
app.add_exception_handler(HTTPException, access_error_handler)
app.include_router(shops.router)
app.include_router(reviews.router)
app.include_router(imports.router)


@app.get("/")
def index(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/admin")
def admin_panel(user: User = Depends(require_admin)):
    return {"message": "Access granted", "username": user.username, "role": "admin"}
