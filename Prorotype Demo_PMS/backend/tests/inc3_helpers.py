"""Shared helpers of the INC-3 tests: TS accounts, template forms, publishing the 2026 templates like scenario S-TPL2026."""
from app.scenarios.inc3_library import publish_2026  # noqa: F401  (re-exported for the tests)

CHR = 'long.pd.004@growthgroup.demo'          # EMP-004 Corporate HR, published the 8 templates (Template_Library)
CHR_2 = 'thao.bt.011@growthgroup.demo'        # EMP-011 Corporate HR (second editor for DR-05)
CAHR_C01 = 'phuong.qt.027@growthgroup.demo'   # EMP-027 Campus HR C01 (TS-29.1)
L1 = 'toan.pv.036@growthgroup.demo'           # EMP-036 Principal C02 (L1 only: Principal có PMS eligible = N từ v20)
EMP = 'quan.cm.022@growthgroup.demo'          # EMP-022 Teacher C01


ALL_CAMPUS = ['C01', 'C02', 'C03', 'C04', 'C05']


def form_of(d: dict, **over) -> dict:
    """Template detail (API) back into a save form."""
    kras = [{'kra_code': k['kra_code'], 'kra_weight': k['kra_weight'],
             'kpis': [{'kpi_code': p['kpi_code'], 'weight_in_kra': p['weight_in_kra']} for p in k['kpis']]} for k in d['kras']]
    return {'template_name': d['template_name'], 'designation_codes': d['designation_codes'],
            'applicable_campus_codes': d['applicable_campus_codes'], 'kras': kras, 'revision': d['revision'], **over}


def kpi_of(d: dict, code: str) -> dict:
    return next(p for k in d['kras'] for p in k['kpis'] if p['kpi_code'] == code)


def kra_of(d: dict, code: str) -> dict:
    return next(k for k in d['kras'] if k['kra_code'] == code)


def levels_of(d: dict, code: str) -> list[dict]:
    """Rubric of a KPI line back into the levels of a rubric form."""
    return [{'level_code': lv['level_code'], 'enabled': lv['enabled'] == 'Y', 'range_from': lv['range_from'],
             'description': lv['description']} for lv in kpi_of(d, code)['rubric']]


def new_kpi(**over) -> dict:
    """A valid KPI form (Percentage, Manual) of KRA-07 Operational Excellence."""
    return {'kra_code': 'KRA-07', 'kpi_name': 'Facility Request Closure', 'description': 'Tỷ lệ phiếu sửa chữa đóng đúng hạn',
            'unit': '%', 'progress_type': 'Percentage', 'direction': 'Higher', 'cumulative': 'N', 'target': 90,
            'achievement_input': 'Manual', 'data_source': None, **over}


def three_kpi_template(**over) -> dict:
    """TS-03.1: a new template with 3 KPI (2 KRA, both tiers 100%)."""
    return {'template_name': 'Facilities Team Template', 'designation_codes': ['DES-FAC'], 'applicable_campus_codes': ALL_CAMPUS,
            'kras': [{'kra_code': 'KRA-07', 'kra_weight': 90, 'kpis': [{'kpi_code': 'OPS-01', 'weight_in_kra': 60},
                                                                       {'kpi_code': 'OPS-03', 'weight_in_kra': 40}]},
                     {'kra_code': 'KRA-09', 'kra_weight': 10, 'kpis': [{'kpi_code': 'VB-01', 'weight_in_kra': 100}]}], **over}
