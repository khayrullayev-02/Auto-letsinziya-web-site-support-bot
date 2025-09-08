#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AvtoLitsenziya Pro - Ma'lumotlar bazasi modellari
"""

from sqlalchemy import (
    Column, Integer, String, Boolean, ForeignKey, DateTime, Text
)
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime

Base = declarative_base()


class User(Base):
    """Foydalanuvchi (superadmin yoki oddiy foydalanuvchi)"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    phone = Column(String(20), unique=True, nullable=False)
    password = Column(String(255), nullable=False)  # hashed password
    role = Column(String(20), default="user")  # superadmin, user
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    organizations = relationship("Organization", back_populates="owner")


class Organization(Base):
    """Tashkilot / Ferma"""
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    inn = Column(String(20), nullable=False)  # STIR / INN
    address = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    director_name = Column(String(150), nullable=True)
    status = Column(String(20), default="pending")  # pending, approved, rejected
    created_at = Column(DateTime, default=datetime.utcnow)

    owner_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="organizations")

    approval = relationship("OrganizationApproval", back_populates="organization", uselist=False)


class OrganizationApproval(Base):
    """Superadmin tomonidan tashkilotni tasdiqlash"""
    __tablename__ = "organization_approvals"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True)  # superadmin id
    status = Column(String(20), default="pending")  # pending, approved, rejected
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    organization = relationship("Organization", back_populates="approval")
