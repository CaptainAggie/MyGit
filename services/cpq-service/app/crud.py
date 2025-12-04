from typing import List, Optional
from sqlmodel import select
from .db import get_session
from .models import Product, ProductBundle, ProductBundleItem, AuditLog

def create_product(product: Product) -> Product:
    with get_session() as session:
        session.add(product)
        session.commit()
        session.refresh(product)
        session.add(AuditLog(entity_type="product", entity_id=product.id, action="create"))
        session.commit()
        return product

def list_products() -> List[Product]:
    with get_session() as session:
        return session.exec(select(Product)).all()

def create_bundle(bundle: ProductBundle, composition: List[dict], user_id: Optional[int] = None) -> ProductBundle:
    """
    composition: list of {product_id: int, quantity: int}
    Only ISV (creator) should call this method to set composition. Composition is persisted in ProductBundleItem rows.
    """
    with get_session() as session:
        session.add(bundle)
        session.commit()
        session.refresh(bundle)
        items = []
        for item in composition:
            bi = ProductBundleItem(bundle_id=bundle.id, product_id=item["product_id"], quantity=item.get("quantity", 1))
            session.add(bi)
            items.append(bi)
        session.commit()
        for i in items:
            session.refresh(i)
        session.add(AuditLog(entity_type="productbundle", entity_id=bundle.id, action="create", user_id=user_id, details=str(composition)))
        session.commit()
        return session.get(ProductBundle, bundle.id)

def get_bundle(bundle_id: int) -> Optional[ProductBundle]:
    with get_session() as session:
        return session.get(ProductBundle, bundle_id)

def update_bundle_metadata(bundle_id: int, **fields) -> Optional[ProductBundle]:
    # metadata updates only (name, description, base_price, visibility)
    allowed = {"name", "description", "base_price", "visibility", "owner_isv_id"}
    with get_session() as session:
        bundle = session.get(ProductBundle, bundle_id)
        if not bundle:
            return None
        for k, v in fields.items():
            if k in allowed:
                setattr(bundle, k, v)
        session.add(bundle)
        session.add(AuditLog(entity_type="productbundle", entity_id=bundle.id, action="update_metadata", details=str(fields)))
        session.commit()
        session.refresh(bundle)
        return bundle
