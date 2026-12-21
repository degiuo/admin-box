from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app import models, schemas
from app.core.deps import require_admin
from app.core.templating import templates

router = APIRouter()


@router.post("/employees", response_model=schemas.EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(employee: schemas.EmployeeCreate, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    db_employee = db.query(models.Employee).filter(models.Employee.full_name == employee.full_name).first()
    if db_employee:
        raise HTTPException(status_code=400, detail="Сотрудник с таким ФИО уже существует")
    new_employee = models.Employee(**employee.model_dump())
    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)
    return new_employee


@router.get("/employees/", response_model=list[schemas.EmployeeResponse])
def get_employees(db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    return db.query(models.Employee).filter(models.Employee.is_deleted == False).all()


@router.delete("/employees/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    employee = db.query(models.Employee).filter(models.Employee.id == employee_id, models.Employee.is_deleted == False).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    
    employee.is_deleted = True
    employee.deleted_at = datetime.now(timezone.utc)
    
    for cred in employee.credentials:
        cred.is_deleted = True
        cred.deleted_at = datetime.now(timezone.utc)
    
    db.commit()
    return None

@router.put("/employees/{employee_id}", response_model=schemas.EmployeeResponse)
def update_employee(employee_id: str, data: schemas.EmployeeUpdate, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    employee = db.query(models.Employee).filter(models.Employee.id == employee_id, models.Employee.is_deleted == False).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(employee, field, value)
    db.commit()
    db.refresh(employee)
    return employee

@router.post("/employees/{employee_id}/restore", status_code=status.HTTP_200_OK)
def restore_employee(employee_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    employee = db.query(models.Employee).filter(models.Employee.id == employee_id, models.Employee.is_deleted == True).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Удалённый сотрудник не найден")
    employee.is_deleted = False
    employee.deleted_at = None
    for cred in employee.credentials:
        cred.is_deleted = False
        cred.deleted_at = None
    db.commit()
    return {"message": f"Сотрудник {employee.full_name} восстановлен"}
    
@router.get("/employees/{employee_id}/edit")
def edit_employee_page(request: Request, employee_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    employee = db.query(models.Employee).filter(models.Employee.id == employee_id, models.Employee.is_deleted == False).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    return templates.TemplateResponse(
        request=request,
        name="edit.html",
        context={"user": user, "employee": employee, "asset": None, "credential": None, "action_url": f"/employees/{employee_id}"}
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