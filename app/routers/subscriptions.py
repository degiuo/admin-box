from fastapi import APIRouter, Depends, HTTPException, status, Request, Form
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.core.database import get_db
from app import models, schemas
from app.core.deps import require_admin
from app.core.templating import templates

router = APIRouter()


@router.get("/subscriptions/", response_model=list[schemas.SubscriptionResponse])
def get_subscriptions(db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    return db.query(models.Subscription).order_by(models.Subscription.expires_at).all()


@router.post("/subscriptions/", response_model=schemas.SubscriptionResponse, status_code=status.HTTP_201_CREATED)
def create_subscription(sub: schemas.SubscriptionCreate, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    new_sub = models.Subscription(**sub.model_dump())
    db.add(new_sub)
    db.commit()
    db.refresh(new_sub)
    return new_sub


@router.put("/subscriptions/{sub_id}", response_model=schemas.SubscriptionResponse)
def update_subscription(sub_id: str, data: schemas.SubscriptionUpdate, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    sub = db.query(models.Subscription).filter(models.Subscription.id == sub_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Подписка не найдена")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(sub, field, value)
    sub.is_notified = False
    db.commit()
    db.refresh(sub)
    return sub


@router.delete("/subscriptions/{sub_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subscription(sub_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    sub = db.query(models.Subscription).filter(models.Subscription.id == sub_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Подписка не найдена")
    db.delete(sub)
    db.commit()
    return None


@router.get("/subscriptions")
def subscriptions_page(request: Request, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    subs = db.query(models.Subscription).order_by(models.Subscription.expires_at).all()
    return templates.TemplateResponse(
        request=request,
        name="subscriptions.html",
        context={"subscriptions": subs, "user": user, "now": datetime.now(timezone.utc)}
    )


@router.get("/subscriptions/add")
def add_subscription_page(request: Request, user: models.User = Depends(require_admin)):
    return templates.TemplateResponse(request=request, name="subscription_form.html", context={"user": user, "sub": None})


@router.post("/subscriptions/add")
def add_subscription_form(
    name: str = Form(...),
    service_url: str = Form(None),
    expires_at: str = Form(...),
    notify_days_before: int = Form(7),
    contact_info: str = Form(...),
    notes: str = Form(None),
    db: Session = Depends(get_db),
    user: models.User = Depends(require_admin)
):
    expires = datetime.strptime(expires_at, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    new_sub = models.Subscription(
        name=name,
        service_url=service_url,
        expires_at=expires,
        notify_days_before=notify_days_before,
        contact_info=contact_info,
        notes=notes
    )
    db.add(new_sub)
    db.commit()
    return RedirectResponse("/subscriptions", status_code=303)


@router.get("/subscriptions/{sub_id}/edit")
def edit_subscription_page(request: Request, sub_id: str, db: Session = Depends(get_db), user: models.User = Depends(require_admin)):
    sub = db.query(models.Subscription).filter(models.Subscription.id == sub_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Подписка не найдена")
    return templates.TemplateResponse(request=request, name="subscription_form.html", context={"user": user, "sub": sub})


@router.post("/subscriptions/{sub_id}/edit")
def edit_subscription_form(
    sub_id: str,
    name: str = Form(...),
    service_url: str = Form(None),
    expires_at: str = Form(...),
    notify_days_before: int = Form(7),
    contact_info: str = Form(...),
    notes: str = Form(None),
    db: Session = Depends(get_db),
    user: models.User = Depends(require_admin)
):
    sub = db.query(models.Subscription).filter(models.Subscription.id == sub_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Подписка не найдена")
    sub.name = name
    sub.service_url = service_url
    sub.expires_at = datetime.strptime(expires_at, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    sub.notify_days_before = notify_days_before
    sub.contact_info = contact_info
    sub.notes = notes
    sub.is_notified = False
    db.commit()
    return RedirectResponse("/subscriptions", status_code=303)