from sqlalchemy import Column, Integer, String, Float, Date, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class Organization(Base):
    """Organization/User model"""
    __tablename__ = "organizations"
    
    id = Column(Integer, primary_key=True, index=True)
    org_name = Column(String(255), nullable=False)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    org_address = Column(String(255))
    org_city = Column(String(100))
    org_state = Column(String(2))
    org_zip = Column(String(10))
    treasurer_name = Column(String(255))
    treasurer_email = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship to receipts
    receipts = relationship("Receipt", back_populates="organization")


class Receipt(Base):
    """Receipt/Invoice model"""
    __tablename__ = "receipts"
    
    id = Column(Integer, primary_key=True, index=True)
    org_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    
    # Business and transaction info
    business_name = Column(String(255))
    purchase_date = Column(Date)
    county = Column(String(100))
    
    # Financial data
    subtotal_amount = Column(Float, default=0.0)
    tax_amount = Column(Float, default=0.0)
    tax_rate = Column(Float, default=0.0)
    total_amount = Column(Float, default=0.0)
    
    # Categorization
    expense_category = Column(String(100))
    is_donation = Column(Boolean, default=False)
    
    # Metadata
    confidence_score = Column(Float, default=0.0)
    document_type = Column(String(50), default='receipt')  # 'receipt' or 'invoice'
    
    # Invoice-specific fields
    order_number = Column(String(100))
    ship_to_address = Column(Text)
    
    # File metadata
    file_name = Column(String(255))
    file_size = Column(Integer)
    
    # Timestamps
    processed_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship to organization
    organization = relationship("Organization", back_populates="receipts")
