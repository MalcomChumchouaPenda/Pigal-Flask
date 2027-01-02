import inspect
from pigal_flask.components.db import DBSecurity


# ---------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_authentification_mixin():
    # Given
    from pigal_flask.mixins.security import AuthenticationMixin

    # When / Then
    assert issubclass(DBSecurity, AuthenticationMixin)


def test_extends_project_loader_mixin():
    # Given
    from pigal_flask.mixins.creation import ProjectLoaderMixin

    # Then
    assert issubclass(DBSecurity, ProjectLoaderMixin)


# ---------------------------------------------------
#  CONFIGURATION
# ----------------------------------------------------


def test_init_security_options_as_abstract_method():
    # Given
    method = DBSecurity.init_security_options

    # When / Then
    assert method.__isabstractmethod__ is True


def test_init_security_options_requires_options():
    # Given
    signature = inspect.signature(DBSecurity.init_security_options)

    # When / Then
    assert list(signature.parameters) == ["self", "options"]

