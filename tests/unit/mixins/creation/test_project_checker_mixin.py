import pytest
from unittest.mock import MagicMock
from pigal_flask.mixins.creation import ProjectCheckerMixin
from pigal_flask.exceptions import (
    InvalidAppConfig,
    InvalidProjectStructure,
    InvalidCommandContext,
)


# -----------------------------------------------------
#  CONSTANTS
# ----------------------------------------------------


@pytest.fixture
def mixin():
    # Given
    return ProjectCheckerMixin()


def test_has_required_project_dirs_constant(mixin):
    # When / Then
    assert mixin.REQUIRED_PROJECT_DIRS == (
        "app",
        "domains/auth",
        "domains/home",
        "themes",
    )


def test_has_required_project_files_constant(mixin):
    # When / Then
    assert mixin.REQUIRED_PROJECT_FILES == ()


# -----------------------------------------------------
#  CONFIG CHECKS
# ----------------------------------------------------


def test_assert_config_exists_raises_error_when_app_config_missing(mixin):
    # Given
    app = MagicMock()
    app.config = {"other": "value"}

    # When / Then
    match_ = "'any' is missing"
    with pytest.raises(InvalidAppConfig, match=match_):
        mixin.assert_config_exists(app, ["any", "other"])


def test_assert_config_exists_does_nothing_when_app_config_valid(mixin):
    # Given
    app = MagicMock()
    app.config = {"any": "value1", "other": "value2"}

    # When / Then
    mixin.assert_config_exists(app, ["any", "other"])


# -----------------------------------------------------
#  DIRECTORY CHECKS
# ----------------------------------------------------


def test_assert_directory_exists_does_nothing_if_required_exists(mixin, tmp_path):
    # Given
    root_dir = tmp_path
    (root_dir / "any").mkdir()
    (root_dir / "other").mkdir()
    required = ["any", "other"]

    # When / Then
    mixin.assert_directory_exists(root_dir, required)


def test_assert_directory_exists_raises_error_if_required_not_exists(mixin, tmp_path):
    # Given
    root_dir = tmp_path
    (root_dir / "other").mkdir()
    required = ["any", "other"]

    # When / Then
    match_ = "'any' is missing"
    with pytest.raises(InvalidProjectStructure, match=match_):
        mixin.assert_directory_exists(root_dir, required)


# -----------------------------------------------------
#  FILES CHECKS
# ----------------------------------------------------


def test_assert_file_exists_does_nothing_if_required_exists(mixin, tmp_path):
    # Given
    root_dir = tmp_path
    (root_dir / "any.py").touch()
    (root_dir / "other.txt").touch()
    required = ["any.py", "other.txt"]

    # When / Then
    mixin.assert_file_exists(root_dir, required)


def test_assert_file_exists_raises_error_if_required_not_exists(mixin, tmp_path):
    # Given
    root_dir = tmp_path
    (root_dir / "other.py").touch()
    required = ["any.txt", "other.py"]

    # When / Then
    match_ = "'any.txt' is missing"
    with pytest.raises(InvalidProjectStructure, match=match_):
        mixin.assert_file_exists(root_dir, required)


# -----------------------------------------------------
#  PROJECT CHECKS
# ----------------------------------------------------


@pytest.mark.parametrize(
    "required, expected",
    [
        (["any"], True),
        (["any", "other"], False),
    ],
)
def test_check_project_dir_checks_required_dirs(mixin, tmp_path, required, expected):
    # Given
    project_dir = tmp_path
    (project_dir / "any").mkdir()
    mixin.REQUIRED_PROJECT_DIRS = required
    mixin.REQUIRED_PROJECT_FILES = []

    # When / Then
    result = mixin.check_project_dir(project_dir)

    # Then
    assert result == expected


@pytest.mark.parametrize(
    "required, expected",
    [
        (["any.py"], True),
        (["any.py", "other.py"], False),
    ],
)
def test_check_project_dir_checks_required_files(mixin, tmp_path, required, expected):
    # Given
    project_dir = tmp_path
    (project_dir / "any.py").touch()
    mixin.REQUIRED_PROJECT_DIRS = []
    mixin.REQUIRED_PROJECT_FILES = required

    # When / Then
    result = mixin.check_project_dir(project_dir)

    # Then
    assert result == expected


# -----------------------------------------------------
#  COMMAND CONTEXT CHECKS
# ----------------------------------------------------


def test_ensure_in_project_checks_root_dir(mixin, tmp_path):
    # Given
    root_dir = tmp_path / "fake"
    mixin.check_project_dir = MagicMock(return_value=True)

    # When
    mixin.ensure_in_project(root_dir, "my-command")

    # Then
    mixin.check_project_dir.assert_called_with(root_dir)


def test_ensure_in_project_raises_error_if_not_project_dir(mixin, tmp_path):
    # Given
    root_dir = tmp_path / "fake"
    mixin.check_project_dir = MagicMock(return_value=False)

    # When / Then
    match_ = "my-command must be executed within project dir"
    with pytest.raises(InvalidCommandContext, match=match_):
        mixin.ensure_in_project(root_dir, "my-command")


def test_ensure_outside_project_checks_root_dir(mixin, tmp_path):
    # Given
    root_dir = tmp_path / "fake"
    mixin.check_project_dir = MagicMock(return_value=False)

    # When
    mixin.ensure_outside_project(root_dir, "my-command")

    # Then
    mixin.check_project_dir.assert_called_with(root_dir)


def test_ensure_outside_project_raises_error_if_project_dir(mixin, tmp_path):
    # Given
    root_dir = tmp_path / "fake"
    mixin.check_project_dir = MagicMock(return_value=True)

    # When / Then
    match_ = "my-command must be executed outside project dir"
    with pytest.raises(InvalidCommandContext, match=match_):
        mixin.ensure_outside_project(root_dir, "my-command")
