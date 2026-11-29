"""Demo tools (approved zone outside the 8 menus) only answer when DEMO_MODE=true."""
from fastapi import APIRouter, Depends

from app.core.config import settings
from app.core.errors import Forbidden


def demo_only():
    if not settings.demo_mode:
        raise Forbidden('DEMO', 'Demo tools chỉ chạy khi bật demo mode')


def demo_router() -> APIRouter:
    """Router for one Demo tools file: prefix /api/demo, guarded by demo_only."""
    return APIRouter(prefix='/api/demo', dependencies=[Depends(demo_only)])
