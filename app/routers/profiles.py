from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app import models
from app.core.deps import require_admin
from app.core.templating import templates

router = APIRouter()


@router.get("/employees/{employee_id}")
def get_employee_profile(
    request: Request,
    employee_id: str,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_admin)
):
    employee = db.query(models.Employee).filter(models.Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={"employee": employee, "asset": None, "user": user}
    )


@router.get("/assets/{asset_id}")
def get_asset_profile(
    request: Request,
    asset_id: str,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_admin)
):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Сервис не найден")
    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={"employee": None, "asset": asset, "user": user}
    )