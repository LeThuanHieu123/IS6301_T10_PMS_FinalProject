"""Menu 2.2 template bản gốc (PM-05 create / edit Draft / publish, PM-06 revoke / edit while Revoked / publish again /
delete, PM-08 rubric). Campus HR reads Published and Revoked templates (DR-04). Rules live in services/template."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.template_models import ResetIn, RevisionIn, RevokeIn, RubricIn, TemplateDetail, TemplateHistoryRow, TemplateIn, TemplateList
from app.core.permissions import Granted, require
from app.data.db import get_db
from app.services.campus import history as campus_history
from app.services.goal import waiting
from app.services.template import history, publish, rubric_edit, templates

router = APIRouter(prefix='/api')


@router.get('/templates', response_model=TemplateList)
def list_templates(cycle: str | None = None, found: list[Granted] = Depends(require('PM-05', 'R')), db: Session = Depends(get_db)):
    out = templates.list_templates(db, found[0].actor, found, cycle)
    campus_view = not templates.sees_all(found)          # goals build on templates: the notice is added here (decision 0023 B2)
    return {**out, 'waiting': waiting.for_campus_hr(db, found[0].actor, campus_view, out['cycle'])}


@router.get('/templates/{code}', response_model=TemplateDetail)
def get_template(code: str, cycle: str | None = None, found: list[Granted] = Depends(require('PM-05', 'R')),
                 db: Session = Depends(get_db)):
    return templates.detail(db, found[0].actor, found, code, cycle)


@router.get('/templates/{code}/history', response_model=list[TemplateHistoryRow])
def get_history(code: str, found: list[Granted] = Depends(require('PM-05', 'R')), db: Session = Depends(get_db)):
    templates.detail(db, found[0].actor, found, code)                      # same visibility as the detail (DR-04)
    ct = templates.own_campus(db, found[0].actor, found, code)
    return campus_history.history(db, ct) if ct is not None else history.history(db, code)   # DR-51 (v18)


@router.post('/templates', response_model=TemplateDetail)
def create_template(data: TemplateIn, found: list[Granted] = Depends(require('PM-05', 'C')), db: Session = Depends(get_db)):
    return templates.create(db, found[0].actor, found, data.model_dump())


@router.put('/templates/{code}', response_model=TemplateDetail)
def save_template(code: str, data: TemplateIn, found: list[Granted] = Depends(require('PM-05', 'U')), db: Session = Depends(get_db)):
    return templates.save(db, found[0].actor, found, code, data.model_dump())     # Revoked: EDIT also needs PM-06 X


@router.delete('/templates/{code}')
def delete_template(code: str, revision: int | None = None, found: list[Granted] = Depends(require('PM-06', 'X')),
                    db: Session = Depends(get_db)):
    templates.remove(db, found[0].actor, code, revision)
    return {'deleted': code}


@router.put('/templates/{code}/rubrics/{kpi_code}', response_model=TemplateDetail)
def edit_rubric(code: str, kpi_code: str, data: RubricIn, found: list[Granted] = Depends(require('PM-08', 'U')),
                db: Session = Depends(get_db)):
    return rubric_edit.edit_one(db, found[0].actor, found, code, kpi_code, data.revision, [x.model_dump() for x in data.levels])


@router.put('/templates/{code}/rubric', response_model=TemplateDetail)
def edit_rubric_chung(code: str, data: RubricIn, found: list[Granted] = Depends(require('PM-08', 'U')), db: Session = Depends(get_db)):
    """Rubric chung of the template (CR-011): KPI lines still Default follow it."""
    return rubric_edit.edit_template(db, found[0].actor, found, code, data.revision, [x.model_dump() for x in data.levels])


@router.post('/templates/{code}/rubric/reset', response_model=TemplateDetail)
def reset_rubric_chung(code: str, data: ResetIn, found: list[Granted] = Depends(require('PM-08', 'U')), db: Session = Depends(get_db)):
    return rubric_edit.reset_template(db, found[0].actor, found, code, data.revision, data.part)


@router.post('/templates/{code}/rubrics/{kpi_code}/reset', response_model=TemplateDetail)
def reset_rubric(code: str, kpi_code: str, data: ResetIn, found: list[Granted] = Depends(require('PM-08', 'U')),
                 db: Session = Depends(get_db)):
    return rubric_edit.reset(db, found[0].actor, found, code, kpi_code, data.revision, data.part)


@router.post('/templates/{code}/publish', response_model=TemplateDetail)
def publish_template(code: str, data: RevisionIn, found: list[Granted] = Depends(require('PM-05', 'A')),
                     db: Session = Depends(get_db)):
    return publish.publish(db, found[0].actor, found, code, data.revision)


@router.post('/templates/{code}/revoke', response_model=TemplateDetail)
def revoke_template(code: str, data: RevokeIn, found: list[Granted] = Depends(require('PM-06', 'X')), db: Session = Depends(get_db)):
    return publish.revoke(db, found[0].actor, found, code, data.revision, data.reason)
