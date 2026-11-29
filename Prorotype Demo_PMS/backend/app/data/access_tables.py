"""User Account and role tables (Data_Dictionary + physical_overrides list_fields: role_codes, assigned_campus as join tables)."""
from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.data.db import Base
from app.data.stamp_columns import Stamped


class Role(Base):
    """ROLE-CHR, ROLE-CAHR, ROLE-L1, ROLE-EMP (xlsx Functional_Role)."""
    __tablename__ = 'role'
    role_code: Mapped[str] = mapped_column(String(12), primary_key=True)
    role_name: Mapped[str] = mapped_column(String(40), nullable=False)
    short: Mapped[str] = mapped_column(String(5), nullable=False, unique=True)      # CHR / CAHR / L1 / EMP (spec keys)


class UserAccount(Stamped, Base):
    """Ghi chú and người / thời gian tạo, cập nhật are prototype fields (CR-015)."""
    __tablename__ = 'user_account'
    username: Mapped[str] = mapped_column(String(100), primary_key=True)
    emp_code: Mapped[str] = mapped_column(String(10), ForeignKey('employee.emp_code'), nullable=False, unique=True)
    status: Mapped[str] = mapped_column(String(10), nullable=False, default='Active')   # Active / Locked
    note: Mapped[str | None] = mapped_column(Text)                   # Ghi chú, ≤ 500 letters with format


class UserAccountRole(Base):
    """role_codes: only manually assigned roles (Corporate HR, Campus HR). L1 and Employee are derived (design 04 §3)."""
    __tablename__ = 'user_account_role'
    username: Mapped[str] = mapped_column(String(100), ForeignKey('user_account.username'), primary_key=True)
    role_code: Mapped[str] = mapped_column(String(12), ForeignKey('role.role_code'), primary_key=True)


class UserAccountCampus(Base):
    """assigned_campus (Corporate HR 'campus phụ trách'; 'Tất cả' = 5 rows). Only for display priority (BR-12.1)."""
    __tablename__ = 'user_account_campus'
    username: Mapped[str] = mapped_column(String(100), ForeignKey('user_account.username'), primary_key=True)
    org_code: Mapped[str] = mapped_column(String(12), ForeignKey('org_unit.org_code'), primary_key=True)
