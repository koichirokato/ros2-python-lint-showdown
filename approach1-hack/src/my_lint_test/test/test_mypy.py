import os

from ament_mypy.main import _generate_mypy_report
import pytest


@pytest.mark.mypy
@pytest.mark.linter
def test_mypy():
    package_root = os.path.dirname(os.path.dirname(__file__))
    config_file = os.path.join(package_root, 'mypy.ini')
    target_dir = os.path.join(package_root, 'my_lint_test')

    report, error_messages, rc = _generate_mypy_report(
        [target_dir], config_file=config_file)

    print(report)
    if error_messages:
        print(error_messages)

    print('\n--- note ---')
    print(
        'bad_msg_type_node.py assigns fields on RobotStatus with the wrong '
        'type, but without the .pyi stubs from rosidl_generator_mypy, mypy '
        'has no way to catch it (a limitation of this approach).'
    )

    # Old-style type hints (typing.List etc.) are not a mypy error on their
    # own (a style issue, not a type error - caught by flake8-pep585
    # instead). The RobotStatus mistype also goes uncaught without stubs, so
    # rc == 0 is expected here. Same meaning as a standard ament_mypy test:
    # fail only on an unexpected error.
    assert rc == 0, error_messages
