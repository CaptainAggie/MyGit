from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import select
from . import crud, models
from .db import get_session

router = APIRouter()

# Products
@router.post("/api/v1/products", response_model=models.Product)
def create_product(payload: models.Product):
    return crud.create_product(payload)

@router.get("/api/v1/products", response_model=List[models.Product])
def list_products():
    return crud.list_products()

# Product Bundles
class BundleCreatePayload(models.ProductBundle):
    composition: List[dict]

@router.post("/api/v1/product-bundles", response_model=models.ProductBundle)
def create_bundle(payload: BundleCreatePayload, user_id: Optional[int] = None):
    # Only ISV should call; minimal auth omitted for scaffold
    composition = payload.composition
    bundle = models.ProductBundle(sku=payload.sku, name=payload.name, description=payload.description, base_price=payload.base_price, owner_isv_id=payload.owner_isv_id, visibility=payload.visibility)
    return crud.create_bundle(bundle, composition, user_id=user_id)

@router.get("/api/v1/product-bundles", response_model=List[models.ProductBundle])
def list_bundles():
    with get_session() as session:
        return session.exec(select(models.ProductBundle)).all()

@router.get("/api/v1/product-bundles/{bundle_id}", response_model=models.ProductBundle)
def get_bundle(bundle_id: int):
    b = crud.get_bundle(bundle_id)
    if not b:
        raise HTTPException(status_code=404, detail="bundle not found")
    return b

@router.patch("/api/v1/product-bundles/{bundle_id}", response_model=models.ProductBundle)
def patch_bundle(bundle_id: int, payload: dict):
    # Do NOT allow updating composition via this endpoint; only metadata
    if "composition" in payload:
        raise HTTPException(status_code=400, detail="Bundle composition is immutable via API; contact ISV or use migration path")
    updated = crud.update_bundle_metadata(bundle_id, **payload)
    if not updated:
        raise HTTPException(status_code=404, detail="bundle not found")
    return updated
