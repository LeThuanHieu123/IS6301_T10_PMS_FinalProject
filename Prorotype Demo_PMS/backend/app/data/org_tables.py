"""Org Unit, Department, Designation, Employee: columns exactly as spec/field_map.yaml (Data_Dictionary)."""
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.data.db import Base


class OrgUnit(Base):
    __tablename__ = 'org_unit'
    org_code: Mapped[str] = mapped_column(String(12), primary_key=True)
    org_name: Mapped[str] = mapped_column(String(100), nullable=False)
    org_type: Mapped[str] = mapped_column(String(20), nullable=False)          # Company / Head Office / Campus
    parent_org_code: Mapped[str | None] = mapped_column(String(12), ForeignKey('org_unit.org_code'))
    city: Mapped[str | None] = mapped_column(String(50))
    school_level: Mapped[str | None] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(10), nullable=False, default='Active')


class Department(Base):
    __tablename__ = 'department'
    dept_code: Mapped[str] = mapped_column(String(10), primary_key=True)
    dept_name: Mapped[str] = mapped_column(String(60), nullable=False)
    used_at: Mapped[str] = mapped_column(String(20), nullable=False)           # HQ / Campus / HQ, Campus
    status: Mapped[str] = mapped_column(String(10), nullable=False, default='Active')


class Designation(Base):
    __tablename__ = 'designation'
    designation_code: Mapped[str] = mapped_column(String(12), primary_key=True)
    name_en: Mapped[str] = mapped_column(String(60), nullable=False)
    name_vn: Mapped[str] = mapped_column(String(60), nullable=False)
    dept_code: Mapped[str] = mapped_column(String(10), ForeignKey('department.dept_code'), nullable=False)
    employee_category: Mapped[str] = mapped_column(String(15), nullable=False)  # Academic / Non-Academic (BR-31)
    pms_eligible: Mapped[str] = mapped_column(String(1), nullable=False)        # Y / N


class Employee(Base):
    __tablename__ = 'employee'
    emp_code: Mapped[str] = mapped_column(String(10), primary_key=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    work_email: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    org_code: Mapped[str] = mapped_column(String(12), ForeignKey('org_unit.org_code'), nullable=False)
    dept_code: Mapped[str] = mapped_column(String(10), ForeignKey('department.dept_code'), nullable=False)
    designation_code: Mapped[str] = mapped_column(String(12), ForeignKey('designation.designation_code'), nullable=False)
    reports_to: Mapped[str | None] = mapped_column(String(10), ForeignKey('employee.emp_code'), index=True)
    functional_manager: Mapped[str | None] = mapped_column(String(10), ForeignKey('employee.emp_code'))
    team: Mapped[str | None] = mapped_column(String(40))
    backup_resource: Mapped[str | None] = mapped_column(String(10), ForeignKey('employee.emp_code'))
    status: Mapped[str] = mapped_column(String(10), nullable=False, default='Active')   # Active / Inactive (HRMS)
