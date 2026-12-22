from unittest.mock import MagicMock
import pytest
from pigal_flask.extensions import ProjectUI


#----------------------------------------------------
#  HIERARCHY
#----------------------------------------------------

def test_uses_project_loader_mixin():
    # Given
    from pigal_flask.internals import ProjectLoaderMixin

    # Then
    assert issubclass(ProjectUI, ProjectLoaderMixin)


#----------------------------------------------------
#  PROPERTIES
#----------------------------------------------------

class FakeUIBlueprint:
    pass


class FakeUINavigation:
    pass


class FakeDBAdmin:
    pass


@pytest.fixture
def ui(monkeypatch):
    # Given
    monkeypatch.setattr("pigal_flask.extensions.UIBlueprint", FakeUIBlueprint)
    monkeypatch.setattr("pigal_flask.extensions.UINavigation", FakeUINavigation)
    monkeypatch.setattr("pigal_flask.extensions.DBAdmin", FakeDBAdmin)
    return ProjectUI()


def test_has_db_admin(ui):
    # Then
    assert isinstance(ui.admin, FakeDBAdmin)


def test_has_ui_navigation(ui):
    # Then
    assert isinstance(ui.navigation, FakeUINavigation)


def test_has_ui_blueprint_class(ui):
    # Then
    assert ui.Blueprint is FakeUIBlueprint


def test_has_private_unauthenticated_handler(ui):
    # Then
    assert ui._unauthenticated_handler is None


def test_has_private_access_denied_handler(ui):
    # Then
    assert ui._access_denied_handler is None


def test_has_rbac(ui):
    # Then
    assert ui.rbac is None

    
#----------------------------------------------------
#  DECORATORS
#----------------------------------------------------


def test_unauthenticated_handler_sets_private_unauthenticated_handler(ui):
    # Given
    func = lambda : True

    # When
    ui.unauthenticated_handler(func)

    # Then
    assert ui._unauthenticated_handler is func


def test_access_denied_handler_sets_private_access_denied_handler(ui):
    # Given
    func = lambda : True

    # When
    ui.access_denied_handler(func)

    # Then
    assert ui._access_denied_handler is func



#----------------------------------------------------
#  BEHAVIORS
#----------------------------------------------------

def test_handle_unauthenticated_calls_private_unauthenticated_handler(ui):
    # Given
    ui._unauthenticated_handler = MagicMock()

    # When
    ui.handle_unauthenticated()

    # Then
    ui._unauthenticated_handler.assert_called_with()

    

def test_handle_access_denied_calls_private_access_denied_handler(ui):
    # Given
    ui._access_denied_handler = MagicMock()

    # When
    ui.handle_access_denied()

    # Then
    ui._access_denied_handler.assert_called_with()


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.config = {
        "PIGAL_PROJECT_NAME": "demo",
        "PIGAL_PROJECT_VERSION": "0.1",
    }
    return app


@pytest.fixture
def ui_before_init(ui):
    # Given
    ui.rbac = MagicMock()
    ui.admin = MagicMock()
    ui.navigation = MagicMock()
    ui.load_project = MagicMock()
    return ui


def test_init_app_loads_project(app, ui_before_init):
    # Given
    ui = ui_before_init

    # When
    ui.init_app(app)

    # Then
    ui.load_project.assert_called_once_with(app)


def test_init_app_calls_db_admin(app, ui_before_init):
    # Given
    ui = ui_before_init

    # When
    ui.init_app(app)

    # Then
    ui.admin.init_app.assert_called_once_with(app)


def test_init_app_calls_ui_navigation(app, ui_before_init):
    # Given
    ui = ui_before_init

    # When
    ui.init_app(app)

    # Then
    ui.navigation.init_app.assert_called_once_with(app)


def test_init_app_registers_pages_blueprints(app, ui_before_init):
    # Given
    demo = MagicMock(bp=FakeUIBlueprint())
    registry = MagicMock(pages={"demo": demo})
    ui = ui_before_init
    ui.load_project.return_value = registry

    # When
    ui.init_app(app)

    # Then
    app.register_blueprint.assert_any_call(demo.bp)


def test_init_app_link_pages_blueprints_to_rbac(app, ui_before_init):
    # Given
    demo = MagicMock(bp=FakeUIBlueprint())
    registry = MagicMock(pages={"demo": demo})
    ui = ui_before_init
    ui.load_project.return_value = registry

    # When
    ui.init_app(app)

    # Then
    assert demo.bp.rbac is ui.rbac
    


def test_init_app_link_pages_blueprints_to_ui(app, ui_before_init):
    # Given
    demo = MagicMock(bp=FakeUIBlueprint())
    registry = MagicMock(pages={"demo": demo})
    ui = ui_before_init
    ui.load_project.return_value = registry

    # When
    ui.init_app(app)

    # Then
    assert demo.bp.ui is ui


def test_add_menu_uses_ui_navigation(ui):
    # Given
    nav = MagicMock()
    ui.navigation = nav

    # When
    ui.add_menu("sidebar", label="Demo")
    ui.add_menu("users", to="sidebar", label="Users")

    # Then
    nav.add_menu.assert_any_call("sidebar", to=None, label="Demo")
    nav.add_menu.assert_any_call("users", to="sidebar", label="Users")


def test_add_link_uses_ui_navigation(ui):
    # Given
    nav = MagicMock()
    ui.navigation = nav

    # When
    ui.add_link("n1", to="bar", label="N1", endpoint="n1")
    ui.add_link("n2", to="bar", label="N2", url="/n2")

    # Then
    nav.add_link.assert_any_call("n1", to="bar", label="N1", endpoint="n1", url=None)
    nav.add_link.assert_any_call("n2", to="bar", label="N2", endpoint=None, url="/n2")


def test_add_admin_view_uses_db_admin(ui):
    # Given
    view = MagicMock()
    admin = MagicMock()
    ui.admin = admin

    # When
    ui.add_admin_view(view)

    # Then
    admin.add_view.assert_called_with(view)
