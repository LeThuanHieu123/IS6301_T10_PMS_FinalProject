"""Import every table module so Base.metadata is complete (Alembic, spec_check, tests)."""
from app.data import (  # noqa: F401
    access_tables,
    campus_tables,
    config_tables,
    feedback_tables,
    goal_tables,
    library_tables,
    norm_tables,
    org_tables,
    system_tables,
    template_tables,
)
