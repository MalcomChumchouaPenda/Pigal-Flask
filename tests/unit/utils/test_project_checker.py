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


def test_check_dir_requires_app_dir(checker, project_dir):
    # Given
    (project_dir / "modules").mkdir()

    # When
    with pytest.raises(InvalidProjectStructure) as exc_info:
        checker._check_dir(project_dir)

    # Then
    err_msg = "'app' directory is required but not found"
    assert str(exc_info.value) == err_msg


def test_check_dir_requires_modules_dir(checker, project_dir):
    # Given
    (project_dir / "app").mkdir()

    # When
    with pytest.raises(InvalidProjectStructure) as exc_info:
        checker._check_dir(project_dir)

    # Then
    err_msg = "'modules' directory is required but not found"
    assert str(exc_info.value) == err_msg


def test_check_config_requires_project_name(checker):
    # Given
    config = {}

    # When
    with pytest.raises(InvalidProjectConfig) as exc_info:
        checker._check_config(config)

    # Then
    assert "'PIGAL_PROJECT_NAME' is missing" in str(exc_info.value)


def test_check_config_requires_project_version(checker):
    # Given
    config = {}

    # When
    with pytest.raises(InvalidProjectConfig) as exc_info:
        checker._check_config(config)

    # Then
    assert "'PIGAL_PROJECT_VERSION' is missing" in str(exc_info.value)


def test_check_config_requires_db_uri_template(checker):
    # Given
    config = {}

    # When
    with pytest.raises(InvalidProjectConfig) as exc_info:
        checker._check_config(config)

    # Then
    assert "'PIGAL_DB_URI_TEMPLATE' is missing" in str(exc_info.value)


def test_check_project_checks_dir_and_config(checker, project_dir):
    # Given
    app = MagicMock()
    app.instance_path = str(project_dir / "app/__init__.py")
    checker._check_config = MagicMock()
    checker._check_dir = MagicMock()

    # When
    checker.check_project(app)

    # Then
    checker._check_dir.assert_called_once_with(str(project_dir))
    checker._check_config.assert_called_once_with(app.config)
