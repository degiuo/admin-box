from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
import csv
import io

from app.core.database import get_db
from app import models
from app.core.deps import require_admin, get_current_user
from app.core.templating import templates
from datetime import datetime, timedelta, timezone

router = APIRouter()


@router.get("/")
def read_root(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse("/login", status_code=303)

    if user.role == "admin":
        employees = db.query(models.Employee).filter(models.Employee.is_deleted == False).order_by(models.Employee.full_name).all()
        assets = db.query(models.Asset).filter(models.Asset.is_deleted == False).order_by(models.Asset.name).all()
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={"q": "", "employees": employees, "assets": assets, "user": user}
        )

    employee = db.query(models.Employee).filter(
        models.Employee.full_name == user.username,
        models.Employee.is_deleted == False
    ).first()
    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={"employee": employee, "asset": None, "user": user}
    )


@router.get("/all/")
def get_all(request: Request, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    employees = db.query(models.Employee).filter(models.Employee.is_deleted == False).order_by(models.Employee.full_name).all()
    assets = db.query(models.Asset).filter(models.Asset.is_deleted == False).order_by(models.Asset.name).all()
    context = {"q": "", "employees": employees, "assets": assets, "user": user}
    return templates.TemplateResponse(request=request, name="results.html", context=context)


@router.get("/search/")
def search_page(request: Request, q: str = None, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    q = q.strip() if q else ""
    if not q:
        return HTMLResponse("")
    search_terms = q.split()
    emp_query = db.query(models.Employee).filter(models.Employee.is_deleted == False)
    for term in search_terms:
        emp_query = emp_query.filter(models.Employee.full_name.ilike(f"%{term}%"))
    employees = emp_query.all()
    asset_query = db.query(models.Asset).filter(models.Asset.is_deleted == False)
    for term in search_terms:
        asset_query = asset_query.filter(models.Asset.name.ilike(f"%{term}%"))
    assets = asset_query.all()
    context = {"q": q, "employees": employees, "assets": assets, "user": user}
    return templates.TemplateResponse(request=request, name="results.html", context=context)


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(models.Employee.__table__.select().limit(1))
        return {"status": "ok", "database": "connected", "message": "Все системы работают штатно"}
    except Exception as e:
        return {"status": "error", "database": "disconnected", "message": f"Ошибка подключения к БД: {str(e)}"}


@router.get("/upload-csv")
def upload_page(request: Request, user: models.User = Depends(require_admin)):
    return templates.TemplateResponse(request=request, name="upload-csv.html")


@router.post("/upload-csv")
async def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Пожалуйста, загрузите файл в формате CSV")
    content = await file.read()
    try:
        decoded = content.decode('utf-8')
    except UnicodeDecodeError:
        decoded = content.decode('cp1251')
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
    return {"message": f"Файл {file.filename} успешно обработан. Добавлено записей: {added_count}", "errors": errors}


@router.get("/add")
def add_page(request: Request, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    employees = db.query(models.Employee).filter(models.Employee.is_deleted == False).order_by(models.Employee.full_name).all()
    assets = db.query(models.Asset).filter(models.Asset.is_deleted == False).order_by(models.Asset.name).all()
    return templates.TemplateResponse(
        request=request,
        name="add.html",
        context={"employees": employees, "assets": assets}
    )


@router.post("/add/employee")
def add_employee_manual(
    full_name: str = Form(...),
    position: str = Form(None),
    department: str = Form(None),
    phone: str = Form(None),
    email: str = Form(None),
    db: Session = Depends(get_db),
    user: models.User = Depends(require_admin)
):
    if db.query(models.Employee).filter(models.Employee.full_name == full_name).first():
        raise HTTPException(status_code=400, detail="Такой сотрудник уже есть")
    new_emp = models.Employee(
        full_name=full_name, position=position, department=department, phone=phone, email=email
    )
    db.add(new_emp)
    db.commit()
    return {"message": f"Сотрудник {full_name} успешно добавлен!"}


@router.post("/add/asset")
def add_asset_manual(
    name: str = Form(...),
    type: str = Form(None),
    ip_address: str = Form(None),
    notes: str = Form(None),
    db: Session = Depends(get_db),
    user: models.User = Depends(require_admin)
):
    if db.query(models.Asset).filter(models.Asset.name == name).first():
        raise HTTPException(status_code=400, detail="Такой сервис уже есть")
    new_asset = models.Asset(name=name, type=type, ip_address=ip_address, notes=notes)
    db.add(new_asset)
    db.commit()
    return {"message": f"Сервис {name} успешно добавлен!"}


@router.post("/add/credential")
def add_credential_manual(
    asset_name: str = Form(...),
    employee_name: str = Form(None),
    login: str = Form(...),
    password: str = Form(...),
    notes: str = Form(None),
    db: Session = Depends(get_db),
    user: models.User = Depends(require_admin)
):
    asset = db.query(models.Asset).filter(models.Asset.name == asset_name).first()
    if not asset:
        raise HTTPException(status_code=404, detail=f"Сервис '{asset_name}' не найден")
    employee = None
    if employee_name:
        employee = db.query(models.Employee).filter(models.Employee.full_name == employee_name).first()
        if not employee:
            raise HTTPException(status_code=404, detail=f"Сотрудник '{employee_name}' не найден")
    new_cred = models.Credential(
        asset_id=asset.id,
        employee_id=employee.id if employee else None,
        login=login,
        password=password,
        notes=notes
    )
    db.add(new_cred)
    db.commit()
    return {"message": f"Пароль для '{asset_name}' успешно добавлен!"}

@router.get("/trash")
def trash_page(request: Request, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    cutoff = datetime.now(timezone.utc) - timedelta(days=7)
    
    # Удаляем физически то, что лежит в корзине больше 7 дней
    db.query(models.Credential).filter(
        models.Credential.is_deleted == True,
        models.Credential.deleted_at < cutoff
    ).delete(synchronize_session=False)
    db.query(models.Employee).filter(
        models.Employee.is_deleted == True,
        models.Employee.deleted_at < cutoff
    ).delete(synchronize_session=False)
    db.query(models.Asset).filter(
        models.Asset.is_deleted == True,
        models.Asset.deleted_at < cutoff
    ).delete(synchronize_session=False)
    db.commit()
    
    deleted_employees = db.query(models.Employee).filter(models.Employee.is_deleted == True).all()
    deleted_assets = db.query(models.Asset).filter(models.Asset.is_deleted == True).all()
    deleted_credentials = db.query(models.Credential).filter(models.Credential.is_deleted == True).all()
    return templates.TemplateResponse(
        request=request,
        name="trash.html",
        context={
            "employees": deleted_employees,
            "assets": deleted_assets,
            "credentials": deleted_credentials,
            "user": user
        }
    )

@router.get("/subscriptions")
def subscriptions_page(request: Request, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    subs = db.query(models.Subscription).order_by(models.Subscription.expires_at).all()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    return templates.TemplateResponse(
        request=request,
        name="subscriptions.html",
        context={"subscriptions": subs, "user": user, "now": now}
    )
    
@router.post("/users/{user_id}/role")
def set_user_role(user_id: str, role: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    target = db.query(models.User).filter(models.User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    if role not in ("admin", "user"):
        raise HTTPException(status_code=400, detail="Неверная роль")
    if target.id == user.id:
        raise HTTPException(status_code=400, detail="Нельзя менять роль самому себе")
    target.role = role
    db.commit()
    return {"message": f"Роль пользователя {target.username} изменена на {role}"}

@router.get("/users")
def users_page(request: Request, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    users = db.query(models.User).order_by(models.User.username).all()
    return templates.TemplateResponse(
        request=request,
        name="users.html",
        context={"users": users, "user": user}
    )