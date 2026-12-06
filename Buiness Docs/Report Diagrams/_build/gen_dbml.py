"""Sinh DBML (full + core) từ model SQLAlchemy thật, ghi chú theo spec/data_dictionary.yaml.
Chạy bằng python của backend venv, cwd = Prorotype Demo_PMS/backend. Tham số: thư mục đầu ra."""
import sys
import yaml
from app.data import all_tables  # noqa: F401
from app.data.db import Base

OUT = sys.argv[1]
dd = yaml.safe_load(open('../spec/data_dictionary.yaml', encoding='utf-8'))
norm = {k.lower().replace(' ', '_').replace('-', '_'): k for k in dd}
norm['rating_scale'] = 'Rating Scale (hard-code)'
st = yaml.safe_load(open('../spec/statuses.yaml', encoding='utf-8'))

GROUPS = {
    'Tổ chức & tài khoản': ('#6c8ebf', ['org_unit', 'department', 'designation', 'employee', 'user_account', 'role',
                                       'user_account_role', 'user_account_campus']),
    'Thư viện KRA - KPI & template': ('#9673a6', ['kra', 'kpi', 'rating_scale', 'template', 'template_version',
                                                 'template_designation', 'template_applicable_campus', 'template_kra_line',
                                                 'template_kpi_line', 'template_rubric_line', 'rubric_line']),
    'Bản campus': ('#d79b00', ['campus_template', 'campus_request', 'campus_snapshot']),
    'Policy & chu kỳ': ('#82b366', ['appraisal_policy', 'appraisal_policy_version', 'appraisal_policy_campus',
                                   'appraisal_cycle']),
    'Goal sheet & đánh giá': ('#6c8ebf', ['goal_sheet', 'goal_line', 'feedback', 'comment_reaction', 'comment_attachment',
                                         'kpi_attachment', 'review_summary', 'achievement_feed']),
    'Chuẩn hóa & công bố': ('#b85450', ['normalization_level', 'normalization_setting', 'guideline_distribution',
                                       'normalization_record', 'normalization_setting_snapshot']),
    'Hệ thống': ('#999999', ['notification', 'notification_setting', 'audit_log', 'job_run', 'system_clock',
                            'hrms_change']),
}
HAND = {  # bảng không có dòng riêng trong Data_Dictionary: mô tả theo code / BR
    'role': 'Role của PMS (Corporate HR, Campus HR, L1 Manager, Employee).',
    'user_account_role': 'Role gán cho tài khoản (một tài khoản nhiều role).',
    'user_account_campus': 'Campus phụ trách của tài khoản HR (chỉ chia việc, BR-12.1).',
    'template_version': 'Lịch sử version của template bản gốc (publish lại thì version + 1, BR-38.6).',
    'template_designation': 'Chức danh áp template (designation based template).',
    'template_applicable_campus': 'Cơ sở áp dụng của template (BR-38.9).',
    'campus_snapshot': 'Bản đang dùng / bản mang sang của template ở campus (BR-39.1, BR-40.2, BR-40.7).',
    'appraisal_policy_version': 'Mỗi lần lưu policy tạo một version, bắt buộc lý do (BR-35.9).',
    'appraisal_policy_campus': 'Campus áp dụng của policy (BR-35.3).',
    'achievement_feed': 'Số achievement đồng bộ từ hệ thống ngoài (giả lập) cho KPI Auto Rating On (BR-18.1).',
    'normalization_level': 'Danh mục mức chuẩn hóa -15% .. +15%, bước 5%, có No Change 0% (BR-23.1).',
    'normalization_setting': 'Cài đặt chuẩn hóa đang dùng (số nhân viên tối thiểu, BR-25.2).',
    'notification': 'Thông báo trong hộp chuông và nhật ký gửi (BR-32.1).',
    'audit_log': 'Nhật ký mọi chuyển status và thao tác (actor, lý do, người làm thay).',
    'job_run': 'Nhật ký system task / job theo lịch (BR-32.1).',
    'system_clock': 'Ngày hệ thống của bản demo (Demo tools).',
    'hrms_change': 'Thay đổi hồ sơ từ HRMS (giả lập): người mới, nghỉ việc, đổi Reports To.',
}
CORE = {
    'org_unit': ['org_name', 'org_type', 'status'],
    'designation': ['name_vn', 'employee_category', 'pms_eligible'],
    'employee': ['full_name', 'status'],
    'kra': ['kra_name', 'status'],
    'kpi': ['kpi_name', 'unit', 'progress_type', 'target', 'achievement_input', 'status'],
    'template': ['template_name', 'version', 'status'],
    'template_kra_line': ['kra_weight'],
    'template_kpi_line': ['weight_in_kra', 'effective_weight'],
    'rubric_line': ['scope', 'level_code', 'range_from', 'range_to', 'enabled'],
    'appraisal_policy': ['appraisal_year', 'self_weight', 'l1_weight', 'self_ext_max_days', 'l1_late_last_date', 'is_active'],
    'appraisal_cycle': ['cycle_code', 'appraisal_year', 'goal_lock_date', 'ye_start_date', 'ye_self_due', 'status'],
    'campus_template': ['base_version', 'status'],
    'goal_sheet': ['status', 'self_missing', 'l1_missing', 'pre_norm_score', 'norm_pct', 'final_score', 'final_level',
                   'published_date'],
    'goal_line': ['kra_weight', 'weight_in_kra', 'target', 'ye_self_level', 'ye_l1_level', 'ye_kpi_score'],
    'normalization_record': ['scope_type', 'level_code', 'reason', 'status'],
}
# Cột vật lý dùng chữ "my_" (Mid-Year) / "pool": không đưa vào bản core cho slide (luật văn phong), xem README.
CORE_SKIP_FK = {'appraisal_cycle': {'cloned_from_id'}, 'goal_sheet': {'previous_snapshot_id', 'source_snapshot_id', 'calibration_pool'},
                'employee': {'functional_manager'},
                'campus_template': {'carried_snapshot_id', 'current_snapshot_id'}, 'template': {'published_by', 'revoked_by'},
                'appraisal_policy': {'created_by', 'updated_by'}, 'goal_sheet_fk_emp': set()}
STATUS_OF = {'kpi': 'KPI', 'kra': 'KRA', 'template': 'Template', 'campus_template': 'Campus Template',
             'campus_request': 'Campus Request', 'appraisal_cycle': 'Appraisal Cycle', 'appraisal_policy': 'Appraisal Policy',
             'goal_sheet': 'Goal Sheet', 'normalization_record': 'Normalization Record', 'user_account': 'User Account'}


import re
# Luật văn phong của BA lead: hiển thị "campus" thay cho "pool", "Mid-Year" thay cho "MY". Tên vật lý ghi ở Note.
SHOW = {'calibration_pool': 'calibration_campus', 'pool_or_emp': 'campus_or_emp', 'min_pool_size': 'min_campus_size'}
MY = {'MY Self-Rated': 'Mid-Year Self Rated', 'MY Manager-Rated': 'Mid-Year Manager Rated', 'MY Completed': 'Mid-Year Completed'}


def words(t):
    for a, b in MY.items():
        t = t.replace(a, b)
    t = re.sub(r'\bMY\b', 'Mid-Year', t)
    return re.sub(r'\b[Pp]ools?\b', 'campus', t)


def q(s):
    return words(s).replace("'", "\\'").replace('\n', ' ')


def col_note(tname, cname):
    ent = norm.get(tname)
    if not ent:
        return None
    for f in dd[ent]:
        if f.get('field') == cname and f.get('note'):
            return str(f['note'])
    return None


def table_note(tname, core=False):
    ent = norm.get(tname)
    if core and tname == 'goal_sheet':
        return f'Data_Dictionary: {ent} | 13 status từ Exception tới Published (spec/statuses.yaml)'
    s = HAND.get(tname) or (f'Data_Dictionary: {ent}' if ent else '')
    if tname in STATUS_OF:
        s += ' | Status: ' + ' / '.join(st[STATUS_OF[tname]]['states'])
    return s


def dtype(c):
    t = str(c.type).lower().replace(', ', ',')
    return {'datetime': 'timestamp'}.get(t, t)


def emit(tables, core=False):
    lines = []
    color = {t: col for _, (col, ts) in GROUPS.items() for t in ts}
    for t in tables:
        pk = t.primary_key.columns.keys()
        fkcols = {c.name for c in t.columns if c.foreign_keys}
        lines.append(f'Table {t.name} [headercolor: {color.get(t.name, "#999999")}] {{')
        for c in t.columns:
            if core:
                skip = CORE_SKIP_FK.get(t.name, set())
                if c.name in skip:
                    continue
                if c.name not in pk and c.name not in CORE[t.name]:
                    if not (c.name in fkcols and all(fk.column.table.name in CORE for fk in c.foreign_keys)):
                        continue
            attrs = []
            if len(pk) == 1 and c.name in pk:
                attrs.append('pk')
                if str(c.type).upper() == 'INTEGER' and c.autoincrement in (True, 'auto'):
                    attrs.append('increment')
            if not c.nullable and c.name not in pk:
                attrs.append('not null')
            n = col_note(t.name, c.name)
            if n and not core:
                attrs.append(f"note: '{q(n)}'")
            a = f' [{", ".join(attrs)}]' if attrs else ''
            if c.name in SHOW:
                if c.name == 'calibration_pool':
                    n = 'Campus chuẩn hóa của nhân viên trong chu kỳ (BR-25.1)'
                attrs =[x for x in attrs if not x.startswith('note:')]
                attrs.append(f"note: '{q(n) + '. ' if n else ''}Tên vật lý trong code: {c.name}'")
                a = f' [{", ".join(attrs)}]'
            nm = SHOW.get(c.name, c.name)
            nm = f'"{nm}"' if nm.lower() in ('note', 'indexes', 'ref', 'enum', 'table') else nm
            lines.append(f'  {nm} {dtype(c)}{a}')
        if len(pk) > 1:
            lines.append('  indexes {')
            lines.append(f'    ({", ".join(pk)}) [pk]')
            lines.append('  }')
        lines.append(f"  Note: '{q(table_note(t.name, core))}'")
        lines.append('}\n')
    return lines


def refs(tables, core=False):
    names = {t.name for t in tables}
    out, seen = [], set()
    for t in tables:
        for fkc in t.foreign_key_constraints:
            tgt = fkc.referred_table.name
            if tgt not in names:
                continue
            src = [c.name for c in fkc.columns]
            dst = [e.column.name for e in fkc.elements]
            if core and any(s in CORE_SKIP_FK.get(t.name, set()) for s in src):
                continue
            if core and len(src) == 1 and src[0] not in CORE[t.name] and src[0] not in t.primary_key.columns.keys() \
                    and not any(fk.column.table.name in CORE for c in fkc.columns for fk in c.foreign_keys):
                continue
            key = (t.name, tuple(src), tgt)
            if key in seen:
                continue
            seen.add(key)
            if len(src) == 1:
                out.append(f'Ref: {t.name}.{SHOW.get(src[0], src[0])} > {tgt}.{dst[0]}')
            else:
                out.append(f'Ref: {t.name}.({", ".join(SHOW.get(x, x) for x in src)}) > {tgt}.({", ".join(dst)})')
    return out


def groups(tables):
    names = {t.name for t in tables}
    out = []
    for g, (col, ts) in GROUPS.items():
        inner = [x for x in ts if x in names]
        if inner:
            out.append(f'TableGroup "{g}" [color: {col}] {{')
            out += [f'  {x}' for x in inner]
            out.append('}\n')
    return out


HEAD = """// PMS (Performance Management System), Nhóm 3. {title}
// Sinh từ model SQLAlchemy thật (Prorotype Demo_PMS/backend/app/data/*_tables.py), ghi chú theo spec/data_dictionary.yaml
// và status theo spec/statuses.yaml. Dán toàn bộ file vào https://dbdiagram.io/d rồi Export PNG / PDF.
// Tên bảng / cột là tên vật lý trong code (tiếng Anh, snake_case); tên nghiệp vụ ở Note.
// Cột có chữ "pool" trong code được hiển thị bằng chữ "campus"; tên vật lý ghi ở Note của cột.
"""
all_t = list(Base.metadata.sorted_tables)
grouped = [t for g in GROUPS.values() for t in g[1]]
missing = [t.name for t in all_t if t.name not in grouped]
assert not missing, missing
order = {n: i for i, n in enumerate(grouped)}
all_t.sort(key=lambda t: order[t.name])
core_t = [t for t in all_t if t.name in CORE]

full = [HEAD.format(title=f'ERD đầy đủ: {len(all_t)} bảng.'), 'Project PMS {', "  database_type: 'PostgreSQL'", '}\n']
full += emit(all_t) + refs(all_t) + [''] + groups(all_t)
open(f'{OUT}/PMS_full.dbml', 'w', encoding='utf-8').write('\n'.join(full))
core = [HEAD.format(title=f'ERD lõi cho slide: {len(core_t)} bảng, chỉ cột khóa và cột nghiệp vụ chính.'),
        'Project PMS_core {', "  database_type: 'PostgreSQL'", '}\n']
core += emit(core_t, core=True) + refs(core_t, core=True) + [''] + groups(core_t)
open(f'{OUT}/PMS_core.dbml', 'w', encoding='utf-8').write('\n'.join(core))
print(len(all_t), len(core_t))
