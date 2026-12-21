from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app import models, schemas
from app.core.deps import require_admin
from app.core.templating import templates

router = APIRouter()


@router.post("/credentials/", response_model=schemas.CredentialResponse, status_code=status.HTTP_201_CREATED)
def create_credentials(credential: schemas.CredentialCreate, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    asset = db.query(models.Asset).filter(models.Asset.id == credential.asset_id, models.Asset.is_deleted == False).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Сервис не найден")
    if credential.employee_id:
        employee = db.query(models.Employee).filter(models.Employee.id == credential.employee_id, models.Employee.is_deleted == False).first()
        if not employee:
            raise HTTPException(status_code=404, detail="Сотрудник не найден")
    new_credential = models.Credential(**credential.model_dump())
    db.add(new_credential)
    db.commit()
    db.refresh(new_credential)
    return new_credential


@router.get("/credentials/", response_model=list[schemas.CredentialResponse])
def get_credentials(db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    return db.query(models.Credential).filter(models.Credential.is_deleted == False).all()


@router.delete("/credentials/{credential_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_credential(credential_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    credential = db.query(models.Credential).filter(models.Credential.id == credential_id, models.Credential.is_deleted == False).first()
    if not credential:
        raise HTTPException(status_code=404, detail="Пароль не найден")
    credential.is_deleted = True
    credential.deleted_at = datetime.now(timezone.utc)
    db.commit()
    return None

@router.put("/credentials/{credential_id}", response_model=schemas.CredentialResponse)
def update_credential(credential_id: str, data: schemas.CredentialUpdate, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    credential = db.query(models.Credential).filter(models.Credential.id == credential_id, models.Credential.is_deleted == False).first()
    if not credential:
        raise HTTPException(status_code=404, detail="Пароль не найден")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(credential, field, value)
    db.commit()
    db.refresh(credential)
    return credential

@router.post("/credentials/{credential_id}/restore", status_code=status.HTTP_200_OK)
def restore_credential(credential_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    credential = db.query(models.Credential).filter(models.Credential.id == credential_id, models.Credential.is_deleted == True).first()
    if not credential:
        raise HTTPException(status_code=404, detail="Удалённый пароль не найден")
    credential.is_deleted = False
    credential.deleted_at = None
    db.commit()
    return {"message": "Пароль восстановлен"}

@router.get("/credentials/{credential_id}/edit")
def edit_credential_page(request: Request, credential_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    credential = db.query(models.Credential).filter(models.Credential.id == credential_id, models.Credential.is_deleted == False).first()
    if not credential:
        raise HTTPException(status_code=404, detail="Пароль не найден")
    return templates.TemplateResponse(
        request=request,
        name="edit.html",
        context={"user": user, "employee": None, "asset": None, "credential": credential, "action_url": f"/credentials/{credential_id}"}
    )
    
@router.delete("/credentials/{credential_id}/permanent", status_code=status.HTTP_204_NO_CONTENT)
def delete_credential_permanent(credential_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    credential = db.query(models.Credential).filter(models.Credential.id == credential_id, models.Credential.is_deleted == True).first()
    if not credential:
        raise HTTPException(status_code=404, detail="Удалённый пароль не найден")
    db.delete(credential)
    db.commit()
    return None