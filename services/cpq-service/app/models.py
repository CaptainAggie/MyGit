from typing import Optional, List
from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship

class Product(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    sku: str = Field(index=True)
    name: str
    description: Optional[str] = None
    base_price: float = 0.0

class ProductBundleItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    bundle_id: int = Field(foreign_key="productbundle.id")
    product_id: int = Field(foreign_key="product.id")
    quantity: int = 1

class ProductBundle(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    sku: str = Field(index=True)
    name: str
    description: Optional[str] = None
    base_price: float = 0.0
    owner_isv_id: Optional[int] = None
    visibility: Optional[str] = None
    # composition stored in ProductBundleItem table
    items: List[ProductBundleItem] = Relationship(back_populates="bundle")

ProductBundleItem.bundle = Relationship(back_populates="items")

class Pricebook(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    currency: str = "USD"
    effective_from: Optional[datetime] = None
    effective_to: Optional[datetime] = None
    owner_isv_id: Optional[int] = None
    visibility: Optional[str] = None

class PricebookEntry(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    pricebook_id: int = Field(foreign_key="pricebook.id")
    product_id: int = Field(foreign_key="product.id")
    list_price: float = 0.0
    allowed_discount_pct: float = 0.0
    min_qty: Optional[int] = None
    max_qty: Optional[int] = None

class Quote(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    partner_id: Optional[int] = None
    created_by: Optional[int] = None
    status: str = "draft"
    currency: str = "USD"
    total_amount: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class QuoteLineItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    quote_id: int = Field(foreign_key="quote.id")
    product_id: Optional[int] = Field(default=None, foreign_key="product.id")
    bundle_id: Optional[int] = Field(default=None, foreign_key="productbundle.id")
    quantity: int = 1
    unit_price: float = 0.0
    line_total: float = 0.0
    discount_pct: float = 0.0

class AuditLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    entity_type: str
    entity_id: Optional[int] = None
    action: str
    user_id: Optional[int] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    details: Optional[str] = None
