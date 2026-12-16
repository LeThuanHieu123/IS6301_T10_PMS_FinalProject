"""CR-036 case-study "Teacher" (Giáo viên) backend tests.
Runs inside conftest.py's rolled-back db fixture (no registry.run inside the suite) and checks the API group field."""
import datetime as dt
from decimal import Decimal

from sqlalchemy import select

from app.data.config_tables import AppraisalCycle, AppraisalPolicy
from app.data.feedback_tables import KpiAttachment
from app.data.goal_tables import GoalSheet
from app.data.library_tables import Kpi, Kra
from app.data.norm_tables import NormalizationRecord, NormalizationSettingSnapshot
from app.data.template_tables import Template, TemplateKpiLine
from app.scenarios import case_study_teacher as cs
from app.scenarios.case_study_data import CAMPUS, CYCLE_CODE, POLICY_CODE, TEACHER
from app.services.goal import build
from app.services.midyear import notes
from app.services.rating import progress, score


def test_demo_scenarios_api_returns_case_study_group_and_order(client):
    r = client.get('/api/demo/scenarios')
    assert r.status_code == 200
    items = r.json()
    cs_items = [x for x in items if x['group'] == 'case_study']
    std_items = [x for x in items if x['group'] == 'standard']
    assert [x['code'] for x in cs_items] == ['CS-GV-1', 'CS-GV-2', 'CS-GV-3', 'CS-GV-4', 'CS-GV-5']
    assert all(x['owner'] == 'CR-036' for x in cs_items)
    assert [x['target_date'] for x in cs_items] == ['2026-12-20', '2027-03-01', '2027-08-01', '2027-12-01', '2027-12-21']
    assert all('L1 duyệt' not in x['title'] for x in cs_items)
    assert len(std_items) >= 1 and all(not x['code'].startswith('CS-GV-') for x in std_items)


def test_case_study_stages_b1_to_b5_end_to_end(db):
    # B1: catalogue + TPL-TCH v2 + POL-2027 Active
    codes = cs.stage_b1(db)
    assert codes == {'obs': 'ACA-07', 'docs': 'ACA-08', 'support': 'KPI-01', 'grading': 'KPI-02',
                     'contact': 'COM-05', 'cpd': 'COM-06'}
    kra10 = db.get(Kra, 'KRA-10')
    assert kra10 is not None and kra10.status == 'Active'
    for code in codes.values():
        k = db.get(Kpi, code)
        assert k is not None and k.status == 'Active'
    tch = db.get(Template, 'TPL-TCH')
    assert (tch.status, tch.version) == ('Published', 2)
    tpl_lines = db.scalars(select(TemplateKpiLine).where(TemplateKpiLine.template_code == 'TPL-TCH')).all()
    assert len(tpl_lines) == 11 and all(x.rubric_status == 'Customized' for x in tpl_lines)
    assert db.get(AppraisalPolicy, POLICY_CODE).status == 'Active'
    assert db.scalar(select(AppraisalCycle).where(AppraisalCycle.cycle_code == CYCLE_CODE)) is None

    # B2: CYC-2027 C01 Active + 19 Goal Submitted (GS-2027-022 on v2)
    cs.step_b2(db)
    cyc = db.scalar(select(AppraisalCycle).where(AppraisalCycle.cycle_code == CYCLE_CODE, AppraisalCycle.org_code == CAMPUS))
    assert cyc is not None and cyc.status == 'Active' and cyc.policy_code == POLICY_CODE
    sheets = db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == CYCLE_CODE).order_by(GoalSheet.emp_code)).all()
    assert len(sheets) == 19 and all(gs.status == 'Goal Submitted' for gs in sheets)
    gs22 = next(gs for gs in sheets if gs.emp_code == TEACHER)
    assert gs22.goal_sheet_id == 'GS-2027-022' and gs22.template_code == 'TPL-TCH' and 'v2' in (gs22.source_version or '')

    # B3: Mid-Year 2027 completed; EMP-022 6.27 -> 3A, COM-06 milestone reached=False
    cs.step_b3(db, codes)
    db.refresh(gs22)
    assert gs22.status == 'MY Completed' and gs22.my_incomplete == 'N'
    lines22 = {x.kpi_code: x for x in build.lines(db, gs22)}
    cpd_ev = progress.evaluate(lines22[codes['cpd']], 'MY', lines22[codes['cpd']].my_self_achievement)
    assert cpd_ev['suggested'] == '4A' and cpd_ev['milestone'] is not None and cpd_ev['milestone']['reached'] is False
    my_rows = [{'kpi_code': x.kpi_code, 'kra_code': x.kra_code, 'kra_weight': x.kra_weight, 'weight_in_kra': x.weight_in_kra,
                'self': x.my_self_level, 'l1': x.my_l1_level} for x in lines22.values()]
    my_calc = score.compute(my_rows, Decimal(30), Decimal(70))
    assert my_calc['total'] == Decimal('6.270000') and my_calc['level'] == '3A'

    # B4: Year-End 2027 done; EMP-022 self 7.68, L1 7.49, pre_norm 7.547 -> 2A, 8 PNG attachments, overflow > 100%
    cs.step_b4(db, codes)
    db.refresh(cyc)
    db.refresh(gs22)
    assert cyc.status == 'Normalization'
    assert all(gs.status == 'Pre-Normalized' for gs in db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == CYCLE_CODE)))
    assert gs22.ye_self_score == Decimal('7.680000')
    assert gs22.ye_l1_score == Decimal('7.490000')
    assert gs22.pre_norm_score == Decimal('7.547000')
    assert gs22.pre_norm_level == '2A'
    lines22 = {x.kpi_code: x for x in build.lines(db, gs22)}
    obs_ev = progress.evaluate(lines22[codes['obs']], 'YE', lines22[codes['obs']].ye_self_achievement)
    assert obs_ev['fill'] > 100 and obs_ev['suggested'] == '2A'
    atts = db.scalars(select(KpiAttachment).where(KpiAttachment.goal_sheet_id == gs22.goal_sheet_id, KpiAttachment.phase == 'YE')).all()
    assert len(atts) == 8
    assert sum(1 for a in atts if a.side == 'Employee') == 4 and sum(1 for a in atts if a.side == 'L1') == 4
    l1_notes = notes.of_sheet(db, gs22, 'L1', 'YE')
    assert 'sổ theo dõi phụ đạo' in l1_notes[codes['support']].content.lower()
    assert l1_notes['VB-02'].content.strip() != ''
    # Verify disabled 1B/2B boundary levels on ACA-08 and KPI-02 (no exact-level trap)
    docs_line, grad_line = lines22[codes['docs']], lines22[codes['grading']]
    assert [progress.evaluate(docs_line, 'YE', Decimal(v))['suggested'] for v in ('100', '99.9', '97.5', '95')] == ['1A', '2A', '2A', '3A']
    assert [progress.evaluate(grad_line, 'YE', Decimal(v))['suggested'] for v in ('100', '95', '90')] == ['1A', '2A', '3A']

    # B5: Normalization + Publish C01 2027
    cs.step_b5(db)
    db.refresh(cyc)
    db.refresh(gs22)
    assert cyc.status == 'Published'
    recs = db.scalars(select(NormalizationRecord).where(NormalizationRecord.cycle_id == cyc.id)).all()
    assert len(recs) >= 1 and all(rec.status == 'Confirmed' for rec in recs)
    assert db.get(NormalizationSettingSnapshot, cyc.id) is not None
    all_sheets = db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == CYCLE_CODE)).all()
    assert len(all_sheets) == 19 and all(gs.status == 'Published' for gs in all_sheets)
    assert gs22.published_date == dt.date(2027, 12, 21)
    assert gs22.final_score is not None and gs22.final_level is not None
