from fastapi import APIRouter, Request, Depends, UploadFile, File
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_admin
from app.models import User
from app.services.import_shops import parse_csv, import_shops

router = APIRouter(prefix="/import", tags=["Import"])
templates = Jinja2Templates(directory="app/templates")

MAX_FILE_SIZE = 1024 * 1024


@router.get("/shops")
def import_page(request: Request, admin: User = Depends(require_admin)):
    return templates.TemplateResponse(request=request, name="import_shops.html")


@router.post("/shops")
def upload_shops(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    try:
        if not (file.filename or "").lower().endswith(".csv"):
            raise ValueError("Допустимы только CSV-файлы")

        content = file.file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise ValueError("Максимальный размер файла — 1 МБ")

        shops = parse_csv(content)

        added, skipped = import_shops(db, shops)

    except ValueError as exc:
        db.rollback()

        return templates.TemplateResponse(
            request=request,
            name="import_shops.html",
            context={"error": str(exc)},
            status_code=400,
        )

    return templates.TemplateResponse(
        request=request,
        name="import_shops.html",
        context={"added": added, "skipped": skipped},
    )
