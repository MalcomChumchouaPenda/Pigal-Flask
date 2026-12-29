from pigal_flask.mixins import DBSecurityMixin


# ---------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_user_service_mixin():
    # Given
    from pigal_flask.mixins import UserServiceMixin

    # When / Then
    assert issubclass(DBSecurityMixin, UserServiceMixin)


def test_extends_authentication_service_mixin():
    # Given
    from pigal_flask.mixins import AuthenticationServiceMixin

    # When / Then
    assert issubclass(DBSecurityMixin, AuthenticationServiceMixin)
