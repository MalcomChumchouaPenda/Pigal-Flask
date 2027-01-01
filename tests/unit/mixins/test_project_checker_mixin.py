import pytest
from unittest.mock import MagicMock
from pigal_flask.exceptions import InvalidAppConfig
from pigal_flask.mixins import ProjectCheckerMixin


# -----------------------------------------------------
#  CONFIG CHECKS
# ----------------------------------------------------


@pytest.fixture
def mixin():
    # Given
    return ProjectCheckerMixin()


def test_assert_config_exists_raises_error_when_app_config_missing(mixin):
    # Given
    app = MagicMock()
    app.config = {"other": "value"}

    # When / Then
    match_ = "'any' is missing in app.config"
    with pytest.raises(InvalidAppConfig, match=match_):
        mixin.assert_config_exists(app, ["any", "other"])


def test_assert_config_exists_does_nothing_when_app_config_valid(mixin):
    # Given
    app = MagicMock()
    app.config = {"any": "value1", "other": "value2"}

    # When / Then
    mixin.assert_config_exists(app, ["any", "other"])
