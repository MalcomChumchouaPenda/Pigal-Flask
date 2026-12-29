from pigal_flask.mixins import AppSecurityMixin


# ---------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_user_service_mixin():
    # Given
    from pigal_flask.mixins import UserServiceMixin

    # When / Then
    assert issubclass(AppSecurityMixin, UserServiceMixin)


def test_extends_role_service_mixin():
    # Given
    from pigal_flask.mixins import RoleServiceMixin

    # When / Then
    assert issubclass(AppSecurityMixin, RoleServiceMixin)


def test_extends_authentication_service_mixin():
    # Given
    from pigal_flask.mixins import AuthenticationServiceMixin

    # When / Then
    assert issubclass(AppSecurityMixin, AuthenticationServiceMixin)


def test_extends_authorization_service_mixin():
    # Given
    from pigal_flask.mixins import AuthorizationServiceMixin

    # When / Then
    assert issubclass(AppSecurityMixin, AuthorizationServiceMixin)
