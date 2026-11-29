"""CR-022 E2E at 2.2 (decision 0024 B2, B3): Corporate HR has no cycle selector; number cards filter the templates."""
import re

import pytest
from conftest import api, token
from playwright.sync_api import Page, expect

CHR = 'EMP-004'           # Corporate HR who published the 7 templates (Template_Library, v20)


def publish_2026() -> None:
    api('/api/demo/scenarios/S-TPL2026', {}, token(CHR))


@pytest.mark.req('PM-05')
def test_cr022_2_2_cards_and_no_cycle_selector_for_corporate_hr(page: Page, login):
    """Decision 0024 B2, B3: the bản gốc has no cycle, so Corporate HR has no cycle selector at 2.2; the number cards
    Tất cả / Academic / Non-Academic filter the list (TPL-DRAFT has no designation yet)."""
    publish_2026()
    login(CHR, '/library/templates')
    expect(page.get_by_role('combobox', name='Chu kỳ')).to_have_count(0)
    cards = page.get_by_role('group', name='Lọc theo nhóm chức danh')
    expect(cards.get_by_role('button', name=re.compile('^Tất cả template'))).to_contain_text('1 template chưa có chức danh')
    cards.get_by_role('button', name=re.compile('^Non-Academic')).click()
    expect(page.locator('main tbody tr')).to_have_count(3)                                 # TPL-ADM, TPL-NAM, TPL-NAS
    cards.get_by_role('button', name=re.compile('^Academic')).click()
    expect(page.locator('main tbody tr')).to_have_count(4)                                 # TPL-AST, TPL-COOR, TPL-SRT, TPL-TCH
