import pytest
from pigal_flask.exceptions import InvalidAppConfig
from pigal_flask.interfaces import ConfigCheckerMixin


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


def test_has_empty_required_config():
    # Given / When / Then
    assert ConfigCheckerMixin.required_config == []


# ----------------------------------------------------
#  BEHAVIORS
# ----------------------------------------------------


@pytest.fixture
def mixin():
    # Given
    return ConfigCheckerMixin()


def test_check_config_raises_error_when_config_missing(mixin):
    # Given
    config = {}
    mixin.required_config = ["DEMO"]

    # Then
    match_ = "'DEMO' is missing in app.config"
    with pytest.raises(InvalidAppConfig, match=match_):
        mixin.check_config(config)
