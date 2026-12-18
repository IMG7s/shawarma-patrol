from fastapi import Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException

templates = Jinja2Templates(directory="app/templates")


async def access_error_handler(request: Request, exc: HTTPException):
    if exc.status_code in (401, 403):
        return templates.TemplateResponse(
            request=request,
            name="error.html",
            context={"code": exc.status_code, "message": exc.detail},
            status_code=exc.status_code,
        )

    return await http_exception_handler(request, exc)
