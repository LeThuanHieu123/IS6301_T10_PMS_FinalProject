"""Tables of menu 2.1 (INC-3): KRA, KPI, Rating Scale (hard-code). Columns exactly as spec/field_map.yaml
(Data_Dictionary); differences are listed in physical_overrides.yaml. kpi.target is required (Data_Dictionary; CR-014 mục 2)."""
from decimal import Decimal

from sqlalchemy import ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.data.db import Base
from app.data.stamp_columns import Stamped


class Kra(Stamped, Base):
    """No weight and no rubric (BR-03.1). Active / Inactive through statuses.yaml (Corporate HR bật / tắt, decision 0014 B2).
    description: Mô tả có định dạng, không bắt buộc (Data_Dictionary KRA | description Text(1000) N từ bản 24; CR-015 mục 4);
    người / thời gian tạo, cập nhật (CR-015 mục 3)."""
    __tablename__ = 'kra'
    kra_code: Mapped[str] = mapped_column(String(10), primary_key=True)
    kra_name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)           # ≤ 1.000 letters (app.core.rich_text)
    status: Mapped[str] = mapped_column(String(10), nullable=False, default='Active')


class Kpi(Stamped, Base):
    """Attributes set only by Corporate HR (BR-42.1); Draft / Active / Inactive through statuses.yaml. No weight (BR-03.1)."""
    __tablename__ = 'kpi'
    kpi_code: Mapped[str] = mapped_column(String(10), primary_key=True)
    kra_code: Mapped[str] = mapped_column(String(10), ForeignKey('kra.kra_code'), nullable=False)
    kpi_name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)   # Text(500): ≤ 500 letters, stored with its format (CR-015)
    unit: Mapped[str | None] = mapped_column(String(20))
    progress_type: Mapped[str] = mapped_column(String(12), nullable=False)        # Percentage / Number
    direction: Mapped[str] = mapped_column(String(8), nullable=False)             # Higher / Lower
    cumulative: Mapped[str] = mapped_column(String(1), nullable=False, default='N')   # Y only for Percentage (BR-42.3)
    target: Mapped[Decimal] = mapped_column(Numeric(14, 4), nullable=False)       # required (Data_Dictionary, CR-014)
    achievement_input: Mapped[str] = mapped_column(String(12), nullable=False)    # Manual / Automation (= Auto Rating)
    data_source: Mapped[str | None] = mapped_column(String(60))
    status: Mapped[str] = mapped_column(String(10), nullable=False)


class RatingScale(Base):
    """The fixed 10 levels 1A … 5B (docx 6.2). `label` is the English label of the sheet; default range in % of target."""
    __tablename__ = 'rating_scale'
    level_code: Mapped[str] = mapped_column(String(2), primary_key=True)
    points: Mapped[int] = mapped_column(Integer, nullable=False)
    label: Mapped[str] = mapped_column(String(40), nullable=False)
    default_from: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    default_to: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    default_description: Mapped[str] = mapped_column(String(500), nullable=False)
