from fastapi import FastAPI, Depends, HTTPException, status
from app.database import engine, get_db, Base
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app import models, schemas

app = FastAPI(title="AdminBox API", version="1.0.0")

@app.post("/employees", response_model=schemas.EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(employee: schemas.EmployeeCreate, db: Session = Depends(get_db)):
    db_employee = db.query(models.Employee).filter(models.Employee.full_name == employee.full_name).first()
    if db_employee:
        raise HTTPException(status_code=400, detail="Сотрудник с таким ФИО уже существует")
    
    new_employee = models.Employee(**employee.model_dump())
    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)
    return new_employee

@app.get("/employees/", response_model=list[schemas.EmployeeResponse])
def get_employees(db: Session = Depends(get_db)):
    return db.query(models.Employee).all()

@app.post("/assets/", response_model=schemas.AssetResponse, status_code=status.HTTP_201_CREATED)
def create_asset(asset: schemas.AssetCreate, db: Session = Depends(get_db)):
    db_asset = db.query(models.Asset).filter(models.Asset.name == asset.name).first()
    if db_asset:
        raise HTTPException(status_code=400, detail="Сервис с таким названием уже существует")
    
    new_asset = models.Asset(**asset.model_dump())
    db.add(new_asset)
    db.commit()
    db.refresh(new_asset)
    return new_asset

@app.get("/assets/", response_model=list[schemas.AssetResponse])
def get_assets(db: Session = Depends(get_db)):
    return db.query(models.Asset).all()

@app.post("/credentials/", response_model=schemas.CredentialResponse, status_code=status.HTTP_201_CREATED)
def create_credentials(credential: schemas.CredentialCreate, db: Session = Depends(get_db)):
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

@app.get("/credentials/", response_model=list[schemas.CredentialResponse])
def get_credentials(db: Session = Depends(get_db)):
    return db.query(models.Credential).all()

@app.get("/")
def read_root():
    return {"message": "AdminBox API Работает!"}

@app.get("/search/")
def search_all(q: str, db: Session = Depends(get_db)):
    employees = db.query(models.Employee).filter(models.Employee.full_name.ilike(f"%{q}%")).all()
    
    assets = db.query(models.Asset).filter(models.Asset.name.ilike(f"%{q}%")).all()
    
    result = {"employees": [], "assets": []}
    
    for emp in employees:
        emp_data = {
            "id": emp.id,
            "full_name": emp.full_name,
            "position": emp.position,
            "credentials": []
        }
        
        for cred in emp.credentials:
            emp_data["credentials"].append({
                "service": cred.asset.name if cred.asset else "Неизвестно",
                "login": cred.login,
                "password": cred.password
            })
        result["employees"].append(emp_data)
        
    for ast in assets:
        ast_data = {
            "id": ast.id,
            "name": ast.name,
            "ip_address": ast.ip_address,
            "credentials": []
        }
        
        for cred in ast.credentials:
            ast_data["credentials"].append({
                "employee": cred.employee.full_name if cred.employee else "Общий доступ",
                "login": cred.login,
                "password": cred.password
            })
        result["assets"].append(ast_data)
        
    return result