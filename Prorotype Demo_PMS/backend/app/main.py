"""FastAPI app of the PMS prototype. The spec is loaded at start-up: a malformed spec stops the app (design 04 §2, §5)."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import (
    accounts,
    appraisal_lists,
    auth,
    campus,
    cycles,
    dashboard,
    demo_accounts,
    demo_achievements,
    demo_clock,
    demo_hrms,
    demo_scenarios,
    demo_yearend,
    employees,
    goal_sheets,
    library,
    midyear,
    normalization,
    notification_settings,
    notifications,
    org_structure,
    policies,
    templates,
    yearend,
)
from app.core import errors, stamps  # noqa: F401  (stamps: người / thời gian tạo, cập nhật, CR-015)
from app.core.spec import get_spec
from app.data import all_tables  # noqa: F401
from app.scenarios import (  # noqa: F401  (INC-1 - INC-8 + CR-036 case-study scenarios)
    case_study_teacher,
    inc1_org,
    inc2_cycle,
    inc3_library,
    inc4_campus,
    inc5_goal,
    inc6_midyear,
    inc7a_yearend,
    inc7b_yearend,
    inc8_norm,
)
from app.services.campus import lock_job  # noqa: F401  (registers the daily auto-reject at lock date, INC-4)
from app.services.cycle import stage_job  # noqa: F401  (registers the daily cycle stage job, INC-2)
from app.services.goal import (
    apply_reminder,  # noqa: F401  (registers the daily TEMPLATE_APPLY_REMINDER, decision 0023 B2)
    reminders,  # noqa: F401  (registers the daily RESUBMIT_OVERDUE reminder, INC-5)
    submit_reminder,  # noqa: F401  (registers the daily GOAL_SUBMIT_REMINDER, CR-021)
)
from app.services.midyear import close_job  # noqa: F401  (registers the daily Mid-Year close, BR-43.3, INC-6)
from app.services.midyear import reminders as midyear_reminders  # noqa: F401  (MY_SELF_REMINDER, MY_L1_REMINDER, INC-6)
from app.services.yearend import (
    due_job,  # noqa: F401  (registers the daily lock at the Year-End self due date, BR-34.2, INC-7a)
    l1_jobs,  # noqa: F401  (L1 lock at the latest date, BR-44.3; YE_L1_REMINDER / YE_L1_LATE_REMINDER, INC-7b)
)
from app.services.yearend import reminders as yearend_reminders  # noqa: F401  (YE_SELF_REMINDER, INC-7a)

get_spec()

app = FastAPI(title='PMS prototype', version='0.1.0')
errors.install(app)
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:5173'], allow_methods=['*'], allow_headers=['*'])
for module in (auth, notifications, org_structure, employees, accounts, library, templates, campus, goal_sheets, midyear,
               appraisal_lists, policies, cycles, notification_settings, demo_accounts, demo_clock, demo_scenarios, demo_hrms,
               demo_achievements, demo_yearend, yearend, normalization, dashboard):
    app.include_router(module.router)


@app.get('/api/health')
def health():
    return {'ok': True}
