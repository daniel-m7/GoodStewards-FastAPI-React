from pydantic import BaseModel, ConfigDict
from datetime import date, datetime
from typing import Optional


class OrganizationBase(BaseModel):
    org_name: str
    username: str
    org_address: Optional[str] = None
    org_city: Optional[str] = None
    org_state: Optional[str] = None
    org_zip: Optional[str] = None
    treasurer_name: Optional[str] = None
    treasurer_email: Optional[str] = None


class OrganizationCreate(OrganizationBase):
    password: str


class Organization(OrganizationBase):
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class ReceiptBase(BaseModel):
    business_name: Optional[str] = None
    purchase_date: Optional[date] = None
    county: Optional[str] = None
    subtotal_amount: Optional[float] = 0.0
    tax_amount: Optional[float] = 0.0
    tax_rate: Optional[float] = 0.0
    total_amount: Optional[float] = 0.0
    expense_category: Optional[str] = None
    is_donation: Optional[bool] = False
    document_type: Optional[str] = 'receipt'
    order_number: Optional[str] = None
    ship_to_address: Optional[str] = None


class ReceiptCreate(ReceiptBase):
    org_id: int


class ReceiptUpdate(ReceiptBase):
    pass


class Receipt(ReceiptBase):
    id: int
    org_id: int
    confidence_score: float
    file_name: Optional[str] = None
    file_size: Optional[int] = None
    processed_at: datetime
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class ReceiptSummary(BaseModel):
    total_receipts: int
    total_tax_amount: float
    total_amount: float
    by_county: dict
    
    model_config = ConfigDict(from_attributes=True)
