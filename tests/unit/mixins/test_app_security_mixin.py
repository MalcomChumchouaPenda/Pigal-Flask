from pigal_flask.mixins import AppSecurityMixin


# ---------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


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
