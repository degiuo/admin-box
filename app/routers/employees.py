from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app import models, schemas
from app.core.deps import require_admin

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
    return db.query(models.Employee).all()

@router.delete("/employees/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    employee = db.query(models.Employee).filter(models.Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    db.query(models.Credential).filter(models.Credential.employee_id == employee_id).delete()
    db.delete(employee)
    db.commit()
    return None