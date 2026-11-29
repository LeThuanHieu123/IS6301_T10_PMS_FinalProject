"""Tables of menu 2.2 (INC-3): template bản gốc and its rubric chung (CR-011), its KRA / KPI lines, rubric lines,
published versions and the status of each campus (design 02 §3). Columns as spec/field_map.yaml; extras in physical_overrides.yaml.
Weights are stored in % (30 = 30%); effective weight = kra_weight × weight_in_kra ÷ 100 (BR-03.2)."""
import datetime as dt
from decimal import Decimal

from sqlalchemy import JSON, Date, DateTime, ForeignKey, ForeignKeyConstraint, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.data.db import Base
from app.data.stamp_columns import Stamped

JSONB_ANY = JSON().with_variant(JSONB(), 'postgresql')


class Template(Stamped, Base):
    """version = number of publishes (v1, v2 after Revoke, BR-38.6); revision = number of saves (DR-05).
    has_submitted_goal is computed on read (physical_overrides computed_fields)."""
    __tablename__ = 'template'
    template_code: Mapped[str] = mapped_column(String(10), primary_key=True)
    template_name: Mapped[str] = mapped_column(String(60), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)            # prototype field, ≤ 1.500 letters with format (CR-014, CR-015)
    version: Mapped[int | None] = mapped_column(Integer)              # None until the first publish (decision 0019 B3)
    status: Mapped[str] = mapped_column(String(10), nullable=False)
    published_by: Mapped[str | None] = mapped_column(String(10), ForeignKey('employee.emp_code'))
    published_date: Mapped[dt.date | None] = mapped_column(Date)
    revoked_by: Mapped[str | None] = mapped_column(String(10), ForeignKey('employee.emp_code'))
    revoked_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True))
    revoke_reason: Mapped[str | None] = mapped_column(Text)
    revision: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    rubric_status: Mapped[str] = mapped_column(String(12), nullable=False)   # rubric chung (CR-011): set by its state machine


class TemplateRubricLine(Base):
    """Rubric chung of the template (CR-011, DR-47): 10 lines, range in % of target. The default rubric of every KPI
    line of the template comes from it (KPI Number: % x target). Flags compare with Rating_Scale."""
    __tablename__ = 'template_rubric_line'
    __table_args__ = (UniqueConstraint('template_code', 'level_code'),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    template_code: Mapped[str] = mapped_column(String(10), ForeignKey('template.template_code', ondelete='CASCADE'), nullable=False)
    level_code: Mapped[str] = mapped_column(String(2), ForeignKey('rating_scale.level_code'), nullable=False)
    enabled: Mapped[str] = mapped_column(String(1), nullable=False, default='Y')
    range_from: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    range_to: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    is_default_range: Mapped[str] = mapped_column(String(1), nullable=False)
    is_default_desc: Mapped[str] = mapped_column(String(1), nullable=False)


class TemplateDesignation(Base):
    """designation_codes (Field List) as a join table: the designations the template applies to, at the campuses of
    template_applicable_campus (DR-20, v18)."""
    __tablename__ = 'template_designation'
    template_code: Mapped[str] = mapped_column(String(10), ForeignKey('template.template_code', ondelete='CASCADE'), primary_key=True)
    designation_code: Mapped[str] = mapped_column(String(12), ForeignKey('designation.designation_code'), primary_key=True)


class TemplateApplicableCampus(Base):
    """applicable_campus_codes (Field List, Cơ sở áp dụng, v18 BR-38.9) as a join table: the campuses that use the
    template. Publish gives New only to these campuses; Campus HR sees a template only when the last published version
    lists his campus (content['applicable_campus_codes'])."""
    __tablename__ = 'template_applicable_campus'
    template_code: Mapped[str] = mapped_column(String(10), ForeignKey('template.template_code', ondelete='CASCADE'), primary_key=True)
    org_code: Mapped[str] = mapped_column(String(12), ForeignKey('org_unit.org_code'), primary_key=True)


class TemplateKraLine(Base):
    __tablename__ = 'template_kra_line'
    __table_args__ = (UniqueConstraint('template_code', 'kra_code'),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    template_code: Mapped[str] = mapped_column(String(10), ForeignKey('template.template_code', ondelete='CASCADE'), nullable=False)
    kra_code: Mapped[str] = mapped_column(String(10), ForeignKey('kra.kra_code'), nullable=False)
    kra_weight: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    sort_order: Mapped[int | None] = mapped_column(Integer)


class TemplateKpiLine(Base):
    """target / auto_rating are read from the KPI (never typed here); the published version keeps the values of the day.
    `status` is the rubric status (entity Rubric of statuses.yaml) so the state machine can move it."""
    __tablename__ = 'template_kpi_line'
    __table_args__ = (UniqueConstraint('template_code', 'kpi_code'),
                      ForeignKeyConstraint(['template_code', 'kra_code'], ['template_kra_line.template_code', 'template_kra_line.kra_code'],
                                           ondelete='CASCADE'))
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    template_code: Mapped[str] = mapped_column(String(10), ForeignKey('template.template_code', ondelete='CASCADE'), nullable=False)
    kpi_code: Mapped[str] = mapped_column(String(10), ForeignKey('kpi.kpi_code'), nullable=False)
    kra_code: Mapped[str] = mapped_column(String(10), nullable=False)
    weight_in_kra: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    effective_weight: Mapped[Decimal] = mapped_column(Numeric(7, 4), nullable=False)
    target: Mapped[Decimal] = mapped_column(Numeric(14, 4), nullable=False)
    auto_rating: Mapped[str] = mapped_column(String(1), nullable=False)
    rubric_status: Mapped[str] = mapped_column(String(12), nullable=False)

    @property
    def status(self) -> str | None:
        return self.rubric_status

    @status.setter
    def status(self, value: str) -> None:
        self.rubric_status = value


class RubricLine(Base):
    """10 lines per KPI line and scope. Scope 'Global' = bản gốc (INC-3); a campus code = rubric of a campus (INC-4).
    No database FK to template_kpi_line (it only holds for scope Global, design 02 §1); the services keep it."""
    __tablename__ = 'rubric_line'
    __table_args__ = (UniqueConstraint('template_code', 'kpi_code', 'scope', 'level_code'),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    template_code: Mapped[str] = mapped_column(String(10), ForeignKey('template.template_code', ondelete='CASCADE'), nullable=False)
    kpi_code: Mapped[str] = mapped_column(String(10), ForeignKey('kpi.kpi_code'), nullable=False)
    scope: Mapped[str] = mapped_column(String(12), nullable=False)
    level_code: Mapped[str] = mapped_column(String(2), ForeignKey('rating_scale.level_code'), nullable=False)
    enabled: Mapped[str] = mapped_column(String(1), nullable=False, default='Y')
    range_from: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    range_to: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    is_default_range: Mapped[str] = mapped_column(String(1), nullable=False)
    is_default_desc: Mapped[str] = mapped_column(String(1), nullable=False)


class TemplateVersion(Base):
    """One row per publish (BR-38.6): the full content of that version, never changed (design 02 §3)."""
    __tablename__ = 'template_version'
    __table_args__ = (UniqueConstraint('template_code', 'version'),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    template_code: Mapped[str] = mapped_column(String(10), ForeignKey('template.template_code', ondelete='CASCADE'), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[dict] = mapped_column(JSONB_ANY, nullable=False)
    published_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    published_by: Mapped[str] = mapped_column(String(10), ForeignKey('employee.emp_code'), nullable=False)


class CampusTemplate(Stamped, Base):
    """One status per template per campus per cycle (BR-41.1, v19 decision 0022 B2). Rows are made by a publish while the
    campus runs a cycle, or by activating a cycle (status New). The bản đang dùng is campus_snapshot current_snapshot_id
    (none until the Campus HR presses Apply in this cycle, BR-39.2); a row made by activating a cycle carries the bản đang
    dùng of the cycle before (carried_snapshot_id, BR-40.7; base_version and override_lines copied from it);
    override_lines lists the items where it differs from the bản gốc version base_version (BR-40.1, keys of
    services/campus/items.py); revision counts the changes of the row (DR-05)."""
    __tablename__ = 'campus_template'
    __table_args__ = (UniqueConstraint('template_code', 'org_code', 'cycle_id', name='uq_campus_template_cycle'),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    template_code: Mapped[str] = mapped_column(String(10), ForeignKey('template.template_code', ondelete='CASCADE'), nullable=False)
    org_code: Mapped[str] = mapped_column(String(12), ForeignKey('org_unit.org_code'), nullable=False)
    cycle_id: Mapped[int] = mapped_column(Integer, ForeignKey('appraisal_cycle.id'), nullable=False)
    carried_snapshot_id: Mapped[int | None] = mapped_column(Integer, ForeignKey('campus_snapshot.id', use_alter=True,
                                                                                 name='fk_campus_template_carried'))
    base_version: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    status_before_request: Mapped[str | None] = mapped_column(String(20))
    override_lines: Mapped[list] = mapped_column(JSONB_ANY, nullable=False, default=list)
    current_snapshot_id: Mapped[int | None] = mapped_column(Integer, ForeignKey('campus_snapshot.id', use_alter=True,
                                                                                 name='fk_campus_template_snapshot'))
    revision: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
