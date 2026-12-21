import sys
from unittest.mock import MagicMock

import pytest
from pigal_flask.utils import ProjectChecker
from pigal_flask.exceptions import InvalidProjectStructure, InvalidProjectConfig


@pytest.fixture
def checker():
    # Given
    return ProjectChecker()


@pytest.fixture
def project_dir(tmp_path_factory):
    # Given
    project_dir = tmp_path_factory.mktemp("fake")
    return project_dir


EXPECTED_DIR = ["app", "modules"]


def test_check_dir_doesnt_raise_error_if_no_missing_dir(checker, project_dir):
    # Given
    for expected in EXPECTED_DIR:
        (project_dir / expected).mkdir()

    # Then
    checker._check_dir(project_dir)


@pytest.mark.parametrize("expected", EXPECTED_DIR)
def test_check_dir_raises_error_when_dir_missing(checker, project_dir, expected):
    # Then
    match_ = f"'{expected}' directory is required but not found"
    with pytest.raises(InvalidProjectStructure, match=match_):
        checker._check_dir(project_dir)


EXPECTED_CONFIG = [
    "PIGAL_PROJECT_NAME",
    "PIGAL_PROJECT_VERSION",
    "PIGAL_DB_URI_TEMPLATE",
]


def test_check_config_doesnt_raise_error_if_no_missing_config(checker):
    # Given
    config = {name: None for name in EXPECTED_CONFIG}

    # Then
    checker._check_config(config)


@pytest.mark.parametrize("expected", EXPECTED_CONFIG)
def test_check_config_raises_error_when_config_missing(checker, expected):
    # Given
    config = {}

    # Then
    match_ = f"'{expected}' is missing in app.config"
    with pytest.raises(InvalidProjectConfig, match=match_):
        checker._check_config(config)


EXPECTED_AUTH_SERVICES = [
    "@rbac.is_authenticated",
    "@rbac.is_authorized",
]


@pytest.fixture
def auth_dir(tmp_path_factory):
    # Given
    project_dir = tmp_path_factory.mktemp("fake")
    return project_dir


def test_check_auth_doesnt_raise_error_if_no_missing_services(checker):
    # Given
    config = {name: None for name in EXPECTED_CONFIG}

    # Then
    checker._check_config(config)


@pytest.mark.parametrize("expected", EXPECTED_CONFIG)
def test_check_config_raises_error_when_config_missing(checker, expected):
    # Given
    config = {}

    # Then
    match_ = f"'{expected}' is missing in app.config"
    with pytest.raises(InvalidProjectConfig, match=match_):
        checker._check_config(config)


@pytest.fixture
def checker_with_steps(checker):
    # Given
    checker._check_config = MagicMock()
    checker._check_dir = MagicMock()
    return checker


@pytest.fixture
def app(project_dir):
    # Given
    app = MagicMock()
    app.instance_path = str(project_dir / "app/__init__.py")
    return app


def test_check_project_checks_dir(checker_with_steps, app, project_dir):
    # Given
    checker = checker_with_steps

    # When
    checker.check_project(app)

    # Then
    checker._check_dir.assert_called_once_with(str(project_dir))


def test_check_project_checks_config(checker_with_steps, app):
    # Given
    checker = checker_with_steps

    # When
    checker.check_project(app)

    # Then
    checker._check_config.assert_called_once_with(app.config)
