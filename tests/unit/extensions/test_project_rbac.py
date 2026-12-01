import sys
import pytest
from unittest.mock import MagicMock
from pigal_flask import extensions as ext
from pigal_flask import exceptions as exc


@pytest.fixture
def rbac():
    # Given
    return ext.ProjectRBAC()


def test_identity_checker_sets_is_authenticated_method(rbac):
    # Given
    method = lambda : True

    # When
    rbac.identity_checker(method)

    # Then
    assert rbac._is_authenticated is method



def test_role_checker_sets_has_roles_method(rbac):
    # Given
    method = lambda *roles: True

    # When
    rbac.role_checker(method)

    # Then
    assert rbac._has_roles is method

    


def test_unauthenticated_handler_sets_on_unauthenticated_method(rbac):
    # Given
    method = lambda : True

    # When
    rbac.unauthenticated_handler(method)

    # Then
    assert rbac._on_unauthenticated is method

    


def test_unauthorized_handler_sets_on_unauthorized_method(rbac):
    # Given
    method = lambda : True

    # When
    rbac.unauthorized_handler(method)

    # Then
    assert rbac._on_unauthorized is method



@pytest.fixture
def rbac_with_security(rbac):
    # Given
    rbac._is_authenticated = MagicMock()
    rbac._has_roles = MagicMock()
    rbac._on_unauthenticated = MagicMock()
    rbac._on_unauthorized = MagicMock()
    return rbac



def test_login_required_allows_authenticated_user(rbac_with_security):
    # Given
    rbac = rbac_with_security
    rbac._is_authenticated.return_value = True

    # When
    @rbac.login_required
    def view():
        return "Hello"

    # Then
    assert view() == "Hello"


def test_login_required_rejects_anonymous(rbac_with_security):
    # Given
    rbac = rbac_with_security
    rbac._is_authenticated.return_value = False
    rbac._on_unauthenticated.return_value = "Login please"
    
    # When
    @rbac.login_required
    def view():
        return "Hello"

    # Then
    assert view() == "Login please"


def test_roles_accepted_allows_authorized_user(rbac_with_security):
    # Given
    rbac = rbac_with_security
    rbac._is_authenticated.return_value = True
    rbac._has_roles.return_value = True
    rbac._on_unauthorized.return_value = "No permission"

    # When
    @rbac.roles_accepted("admin")
    def view():
        return "Hi"

    # Then
    assert view() == "Hi"


def test_roles_accepted_rejects_missing_role(rbac_with_security):
    # Given
    rbac = rbac_with_security
    rbac._is_authenticated.return_value = True
    rbac._has_roles.return_value = False
    rbac._on_unauthorized.return_value = "No permission"

    # When
    @rbac.roles_accepted("admin")
    def view():
        return "Hi"

    # Then
    assert view() == "No permission"


def test_roles_accepted_rejects_anonymous(rbac_with_security):
    # Given
    rbac = rbac_with_security
    rbac._is_authenticated.return_value = False
    rbac._on_unauthenticated.return_value = "Login please"

    # When
    @rbac.roles_accepted("admin")
    def view():
        return "Hi"

    # Then
    assert view() == "Login please"


@pytest.fixture
def project_dir(tmp_path_factory, monkeypatch):
    # Given
    project_dir = tmp_path_factory.mktemp("fake")
    auth_dir = project_dir / "modules/auth"
    auth_dir.mkdir(parents=True)
    (auth_dir / "services.py").touch()
    monkeypatch.syspath_prepend(str(project_dir))
    return project_dir


@pytest.fixture
def app_without_config(project_dir):
    # Given
    app = MagicMock()
    app.instance_path = str(project_dir / "app/__init__.py")
    return app


@pytest.fixture
def clean_imports():
    # Given
    target = "modules.auth.services"
    sys.modules.pop(target, None)
    yield target
    sys.modules.pop(target, None) # Netooyage


@pytest.mark.usefixtures("clean_imports")
def test_init_app_imports_auth_services(rbac, app_without_config):
    # Given
    app = app_without_config
    target = "modules.auth.services"

    # When
    rbac.init_app(app)

    # Then
    assert target in sys.modules
