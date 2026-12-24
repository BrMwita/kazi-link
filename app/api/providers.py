from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.alerts import notify_new_request

from app.db import get_db
from app.models import Provider, ServiceRequest
from app.schemas import (
    ProviderCreate,
    ProviderRead,
    ServiceRequestCreate,
    ServiceRequestRead,
)

router = APIRouter(tags=["kazi"])


@router.post("/providers", response_model=ProviderRead, status_code=status.HTTP_201_CREATED)
def create_provider(payload: ProviderCreate, db: Session = Depends(get_db)):
    provider = Provider(**payload.model_dump())
    db.add(provider)
    db.commit()
    db.refresh(provider)
    return provider


@router.get("/providers", response_model=list[ProviderRead])
def list_providers(
    category: str | None = Query(default=None),
    location: str | None = Query(default=None),
    include_unapproved: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    stmt = select(Provider).order_by(Provider.created_at.desc())
    if not include_unapproved:
        stmt = stmt.where(Provider.approved.is_(True))
    if category:
        stmt = stmt.where(Provider.category.ilike(f"%{category}%"))
    if location:
        stmt = stmt.where(Provider.location.ilike(f"%{location}%"))
    return db.scalars(stmt).all()


@router.get("/providers/{provider_id}", response_model=ProviderRead)
def get_provider(provider_id: int, db: Session = Depends(get_db)):
    provider = db.get(Provider, provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return provider


@router.post("/providers/{provider_id}/approve", response_model=ProviderRead)
def approve_provider(provider_id: int, db: Session = Depends(get_db)):
    provider = db.get(Provider, provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    provider.approved = True
    db.commit()
    db.refresh(provider)
    return provider


@router.delete("/providers/{provider_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_provider(provider_id: int, db: Session = Depends(get_db)):
    provider = db.get(Provider, provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    db.delete(provider)
    db.commit()


@router.post("/requests", response_model=ServiceRequestRead, status_code=status.HTTP_201_CREATED)
def create_request(payload: ServiceRequestCreate, db: Session = Depends(get_db)):
    req = ServiceRequest(**payload.model_dump())
    db.add(req)
    db.commit()
    db.refresh(req)

    notify_new_request(
        client_name=req.client_name,
        client_contact=req.client_contact,
        message=req.message,
        provider_id=req.provider_id,
    )
    return req

@router.get("/requests", response_model=list[ServiceRequestRead])
def list_requests(db: Session = Depends(get_db)):
    return db.scalars(
        select(ServiceRequest).order_by(ServiceRequest.created_at.desc())
    ).all()