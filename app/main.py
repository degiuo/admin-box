from fastapi import FastAPI, Depends, HTTPException, status, Request, UploadFile, File
from fastapi.responses import HTMLResponse
from app.database import engine, get_db, Base
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app import models, schemas
from fastapi.templating import Jinja2Templates
import csv
import io


app = FastAPI(title="AdminBox API", version="1.0.0")
templates = Jinja2Templates(directory="app/templates")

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

@app.get("/", response_class=HTMLResponse)
def read_root(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", content={"q": ""})

@app.get("/search/")
def search_page(request: Request, q: str = None, db: Session = Depends(get_db)):
    q = q.strip() if q else ""
    
    if not q:
        return HTMLResponse("")

    search_terms = q.split()
    
    emp_query = db.query(models.Employee)
    for term in search_terms:
        emp_query = emp_query.filter(models.Employee.full_name.ilike(f"%{term}%"))
    employees = emp_query.all()

    asset_query = db.query(models.Asset)
    for term in search_terms:
        asset_query = asset_query.filter(models.Asset.name.ilike(f"%{term}%"))
    assets = asset_query.all()

    context = {"q": q, "employees": employees, "assets": assets}
    
    return templates.TemplateResponse(request=request, name="results.html", context=context)
    
@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(models.Employee.__table__.select().limit(1))
        return {
            "status": "ok", 
            "database": "connected", 
            "message": "Все системы работают штатно"
        }
    except Exception as e:
        return {
            "status": "error", 
            "database": "disconnected", 
            "message": f"Ошибка подключения к БД: {str(e)}"
        }
    
    
@app.get("/employees/{employee_id}")
def get_employee_profile(request: Request, employee_id: str, db: Session = Depends(get_db)):
    employee = db.query(models.Employee).filter(models.Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    
    return templates.TemplateResponse(
        request=request, 
        name="profile.html", 
        context={"employee": employee, "title": f"Профиль: {employee.full_name}"}
    )

@app.get("/assets/{asset_id}")
def get_asset_profile(request: Request, asset_id: str, db: Session = Depends(get_db)):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Сервис не найден")
    
    return templates.TemplateResponse(
        request=request, 
        name="profile.html", 
        context={"asset": asset, "title": f"Сервис: {asset.name}"}
    )
    
    
@app.get("/upload")
def upload_page(request: Request):
    return templates.TemplateResponse(request=request, name="upload.html")

@app.post("/upload")
async def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Пожалуйста, загрузите файл в формате CSV")

    content = await file.read()
    decoded = content.decode('utf-8')
    
    reader = csv.DictReader(io.StringIO(decoded))
    
    added_count = 0
    errors = []

    for row in reader:
        try:
            if 'employee' in file.filename.lower():
                existing = db.query(models.Employee).filter(models.Employee.full_name == row['full_name']).first()
                if not existing:
                    new_emp = models.Employee(
                        full_name=row['full_name'],
                        position=row.get('position'),
                        department=row.get('department'),
                        phone=row.get('phone'),
                        email=row.get('email')
                    )
                    db.add(new_emp)
                    added_count += 1

            elif 'asset' in file.filename.lower():
                existing = db.query(models.Asset).filter(models.Asset.name == row['name']).first()
                if not existing:
                    new_asset = models.Asset(
                        name=row['name'],
                        type=row.get('type'),
                        ip_address=row.get('ip_address'),
                        notes=row.get('notes')
                    )
                    db.add(new_asset)
                    added_count += 1

            elif 'credential' in file.filename.lower():
                asset = db.query(models.Asset).filter(models.Asset.name == row['asset_name']).first()
                employee = None
                if row.get('employee_name'):
                    employee = db.query(models.Employee).filter(models.Employee.full_name == row['employee_name']).first()
                
                if asset:
                    new_cred = models.Credential(
                        asset_id=asset.id,
                        employee_id=employee.id if employee else None,
                        login=row['login'],
                        password=row['password'],
                        notes=row.get('notes')
                    )
                    db.add(new_cred)
                    added_count += 1
                else:
                    errors.append(f"Сервис '{row['asset_name']}' не найден для логина {row['login']}")

        except Exception as e:
            errors.append(f"Ошибка в строке {row}: {str(e)}")

    db.commit()
    
    return {
        "message": f"Файл {file.filename} успешно обработан. Добавлено записей: {added_count}",
        "errors": errors
    }