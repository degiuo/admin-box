from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app import models, schemas
from app.core.deps import require_admin

router = APIRouter()


@router.post("/credentials/", response_model=schemas.CredentialResponse, status_code=status.HTTP_201_CREATED)
def create_credentials(credential: schemas.CredentialCreate, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    asset = db.query(models.Asset).filter(models.Asset.id == credential.asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Сервис не найден")
    if credential.employee_id:
        employee = db.query(models.Employee).filter(models.Employee.id == credential.employee_id).first()
        if not employee:
            raise HTTPException(status_code=404, detail="Сотрудник не найден")
    new_credential = models.Credential(**credential.model_dump())
    db.add(new_credential)
    db.commit()
    db.refresh(new_credential)
    return new_credential


@router.get("/credentials/", response_model=list[schemas.CredentialResponse])
def get_credentials(db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    return db.query(models.Credential).all()

@router.delete("/credentials/{credential_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_credential(credential_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    credential = db.query(models.Credential).filter(models.Credential.id == credential_id).first()
    if not credential:
        raise HTTPException(status_code=404, detail="Пароль не найден")
    db.delete(credential)
    db.commit()
    return None