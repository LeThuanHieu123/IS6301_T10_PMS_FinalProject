"""A KPI changed in 2.1: the template bản gốc lines that use it follow. Target and Auto Rating of a line are read from
the KPI (BR-03.1); the default range of a KPI Number = % × target (BR-05.1, rule in rubric.refresh_defaults_for_kpi).

Only templates that can still be edited meet this case (Draft / Revoked): a KPI in a Published template has target,
progress type and Achievement Input locked (BR-42.2). Every template touched gets a new revision, so someone who opened
it before is asked to reload before saving (DR-05). Example: OPS-03 target 4.2 → 4 raises the revision of TPL-NAS."""
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.library_tables import Kpi
from app.data.template_tables import Template, TemplateKpiLine
from app.services.template import revision
from app.services.template.rubric import refresh_defaults_for_kpi, same_number


def follow(db: Session, kpi: Kpi, before_target: Decimal | None, before_type: str) -> None:
    q = (select(TemplateKpiLine).join(Template, Template.template_code == TemplateKpiLine.template_code)
         .where(TemplateKpiLine.kpi_code == kpi.kpi_code, Template.status != 'Published'))
    auto = 'Y' if kpi.achievement_input == 'Automation' else 'N'
    touched = set()
    for line in db.scalars(q).all():
        if not same_number(line.target, kpi.target) or line.auto_rating != auto:
            line.target, line.auto_rating = kpi.target, auto
            touched.add(line.template_code)
    if not same_number(before_target, kpi.target) or before_type != kpi.progress_type:
        touched.update(refresh_defaults_for_kpi(db, kpi))
    for code in sorted(touched):
        revision.bump(db.get(Template, code))
    db.flush()
