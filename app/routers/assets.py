from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app import models, schemas
from app.core.deps import require_admin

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
    return db.query(models.Asset).all()

@router.delete("/assets/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_asset(asset_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Сервис не найден")
    db.query(models.Credential).filter(models.Credential.asset_id == asset_id).delete()
    db.delete(asset)
    db.commit()
    return None