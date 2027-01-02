import inspect
from pigal_flask.components.api import APISecurity


# ---------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_authentification_mixin():
    # Given
    from pigal_flask.mixins.security import AuthenticationMixin

    # When / Then
    assert issubclass(APISecurity, AuthenticationMixin)


def test_extends_authorizationtion_mixin():
    # Given
    from pigal_flask.mixins.security import AuthorizationMixin

    # When / Then
    assert issubclass(APISecurity, AuthorizationMixin)


def test_extends_project_loader_mixin():
    # Given
    from pigal_flask.mixins.creation import ProjectLoaderMixin

    # Then
    assert issubclass(APISecurity, ProjectLoaderMixin)


# ---------------------------------------------------
#  CONFIGURATION
# ----------------------------------------------------


def test_init_security_options_as_abstract_method():
    # Given
    method = APISecurity.init_security_options

    # When / Then
    assert method.__isabstractmethod__ is True


def test_init_security_options_requires_options():
    # Given
    signature = inspect.signature(APISecurity.init_security_options)

    # When / Then
    assert list(signature.parameters) == ["self", "options"]

