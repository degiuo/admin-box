from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app import models, schemas
from app.core.deps import require_admin
from app.core.templating import templates

router = APIRouter()


@router.post("/assets/", response_model=schemas.AssetResponse, status_code=status.HTTP_201_CREATED)
def create_asset(asset: schemas.AssetCreate, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    db_asset = db.query(models.Asset).filter(models.Asset.name == asset.name).first()
    if db_asset:
        raise HTTPException(status_code=400, detail="Сервис с таким названием уже существует")
    new_asset = models.Asset(**asset.model_dump())
    db.add(new_asset)
    db.commit()
    db.refresh(new_asset)
    return new_asset


@router.get("/assets/", response_model=list[schemas.AssetResponse])
def get_assets(db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    return db.query(models.Asset).filter(models.Asset.is_deleted == False).all()


@router.delete("/assets/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_asset(asset_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id, models.Asset.is_deleted == False).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Сервис не найден")
    
    asset.is_deleted = True
    asset.deleted_at = datetime.now(timezone.utc)
    
    for cred in asset.credentials:
        cred.is_deleted = True
        cred.deleted_at = datetime.now(timezone.utc)
    
    db.commit()
    return None

@router.put("/assets/{asset_id}", response_model=schemas.AssetResponse)
def update_asset(asset_id: str, data: schemas.AssetUpdate, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id, models.Asset.is_deleted == False).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Сервис не найден")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(asset, field, value)
    db.commit()
    db.refresh(asset)
    return asset

@router.post("/assets/{asset_id}/restore", status_code=status.HTTP_200_OK)
def restore_asset(asset_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id, models.Asset.is_deleted == True).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Удалённый сервис не найден")
    asset.is_deleted = False
    asset.deleted_at = None
    for cred in asset.credentials:
        cred.is_deleted = False
        cred.deleted_at = None
    db.commit()
    return {"message": f"Сервис {asset.name} восстановлен"}

@router.get("/assets/{asset_id}/edit")
def edit_asset_page(request: Request, asset_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id, models.Asset.is_deleted == False).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Сервис не найден")
    return templates.TemplateResponse(
        request=request,
        name="edit.html",
        context={"user": user, "employee": None, "asset": asset, "credential": None, "action_url": f"/assets/{asset_id}"}
    )
    
@router.delete("/employees/{employee_id}/permanent", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee_permanent(employee_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    employee = db.query(models.Employee).filter(models.Employee.id == employee_id, models.Employee.is_deleted == True).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Удалённый сотрудник не найден")
    db.query(models.Credential).filter(models.Credential.employee_id == employee_id).delete(synchronize_session=False)
    db.delete(employee)
    db.commit()
    return None