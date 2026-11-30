"""CR-026 mục I (decision 0028 C4): the sentence of a refused status change uses the name on screen ("Self Rated"), not the
name in statuses.yaml ("MY Self-Rated"); the data and the audit keep the original name."""
import pytest

from app.core import state_machine
from app.core.errors import TransitionError
from app.core.status_label import label


def test_a_refused_change_says_self_rated():
    with pytest.raises(TransitionError) as e:
        state_machine.find('Goal Sheet', 'MY Self-Rated', 'submit_my_self')      # the employee already submitted
    assert '"Self Rated"' in str(e.value) and 'MY Self-Rated' not in str(e.value)


def test_names_on_screen():
    assert [label(s) for s in ('MY Self-Rated', 'MY Manager-Rated', 'MY Completed', 'Assigned')] == [
        'Self Rated', 'Manager Rated', 'Mid-Year Completed', 'Assigned']
