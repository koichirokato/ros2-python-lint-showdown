import os

from ament_flake8.main import main_with_errors
import pytest


@pytest.mark.flake8
@pytest.mark.linter
def test_flake8():
    package_root = os.path.dirname(os.path.dirname(__file__))
    config_file = os.path.join(package_root, '.flake8')

    rc, errors = main_with_errors(argv=['--config={0}'.format(config_file)])

    print('\n'.join(errors))
    print('\n--- detected error codes ---')
    codes = sorted({e.split(': ')[1].split(' ')[0] for e in errors if ': ' in e})
    print(codes)

    # Same meaning as a standard ament_flake8 test: fail if there is even one violation
    assert rc == 0, '\n' + '\n'.join(errors)
