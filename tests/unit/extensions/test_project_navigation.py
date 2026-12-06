import sys
from unittest.mock import MagicMock

import pytest
from pigal_flask.extensions import ProjectNavigation


@pytest.fixture
def nav():
    # Given
    return ProjectNavigation()


def test_has_private_entries_list(nav):
    # Then
    assert nav._entries == []


def test_has_private_menus_dict(nav):
    # Then
    assert nav._menus == {}


def test_has_private_registry(nav):
    # Then
    assert nav._registry is None


def test_add_menu_as_root_menu(nav):
    # When
    nav.add_menu("sidebar", label="Demo")

    # Then
    assert nav._entries[0]["id"] == "sidebar"
    assert nav._entries[0]["label"] == "Demo"
    assert nav._entries[0]["parent"] == None


def test_add_menu_as_child_menu(nav):
    # When
    nav.add_menu("users", to="sidebar", label="Users")

    # Then
    assert nav._entries[0]["id"] == "users"
    assert nav._entries[0]["label"] == "Users"
    assert nav._entries[0]["parent"] == "sidebar"


def test_add_link_to_menu_with_endpoint(nav):
    # When
    nav.add_link(
        "users.index",
        to="sidebar",
        label="All users",
        endpoint="users.index",
    )

    # Then
    assert nav._entries[0]["id"] == "users.index"
    assert nav._entries[0]["label"] == "All users"
    assert nav._entries[0]["parent"] == "sidebar"
    assert nav._entries[0]["endpoint"] == "users.index"


def test_add_link_to_menu_with_url(nav):
    # When
    nav.add_link(
        "users.index",
        to="sidebar",
        label="All users",
        url="/users/all",
    )

    # Then
    assert nav._entries[0]["id"] == "users.index"
    assert nav._entries[0]["label"] == "All users"
    assert nav._entries[0]["parent"] == "sidebar"
    assert nav._entries[0]["url"] == "/users/all"


@pytest.mark.parametrize(
    "uid",
    [
        "public_primary_nav",
        "public_secondary_nav",
        "public_utility_nav",
        "public_account_nav",
        "public_legal_nav",
        "public_social_nav",
        "auth_primary_nav",
        "auth_utility_nav",
        "dashboard_primary_nav",
        "dashboard_secondary_nav",
        "dashboard_utility_nav",
        "dashboard_account_nav",
    ],
)
def test_build_navigation_add_default_root_entries(nav, uid):
    # Given
    nav.add_menu = MagicMock()

    # When
    nav._build_navigation()

    # Then
    nav.add_menu.assert_any_call(uid)


def test_build_menus_with_empty_entries(nav):
    # Given
    nav._entries = []

    # When
    nav._build_menus()

    # Then
    assert nav._menus == {}


def test_build_menus_with_single_root_menu_entry(nav):
    # Given
    nav._entries = [{"id": "a", "label": "A", "parent": None}]

    # When
    nav._build_menus()

    # Then
    assert nav._menus == {"a": {"id": "a", "label": "A", "children": []}}


def test_build_menus_with_sibling_menu_entries(nav):
    # Given
    nav._entries = [
        {"id": "x", "label": "X", "parent": "y"},
        {"id": "y", "label": "Y", "parent": None},
        {"id": "z", "label": "Z", "parent": "y"},
    ]

    # When
    nav._build_menus()

    # Then
    assert nav._menus["y"]["children"] == [
        {"id": "x", "label": "X", "children": []},
        {"id": "z", "label": "Z", "children": []},
    ]


def test_build_menus_with_nested_menu_entries(nav):
    # Given
    nav._entries = [
        {"id": "a", "label": "A", "parent": None},
        {"id": "b", "label": "B", "parent": "a"},
        {"id": "c", "label": "C", "parent": "b"},
    ]

    # When
    nav._build_menus()

    # Then
    assert nav._menus["a"]["children"][0]["id"] == "b"
    assert nav._menus["a"]["children"][0]["children"][0]["id"] == "c"


def test_build_menus_with_link_entries(nav):
    # Given
    nav._entries = [
        {"id": "x", "label": "X", "parent": None},
        {"id": "y", "label": "Y", "url": "/y", "endpoint": None, "parent": "x"},
        {"id": "z", "label": "Z", "url": None, "endpoint": "demo.z", "parent": "x"},
    ]

    # When
    nav._build_menus()

    # Then
    assert nav._menus["x"]["children"] == [
        {"id": "y", "label": "Y", "url": "/y", "endpoint": None},
        {"id": "z", "label": "Z", "url": None, "endpoint": "demo.z"},
    ]


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.jinja_env.globals = {}
    return app


@pytest.fixture
def registry_cls(monkeypatch):
    # Given
    registry = MagicMock()
    registry_cls = MagicMock(return_value=registry)
    monkeypatch.setattr("pigal_flask.extensions.ModuleRegistry", registry_cls)
    return registry_cls


def test_inspect_project_creates_registry(app, registry_cls, nav):
    # When
    nav._inspect_project(app)

    # Then
    registry_cls.assert_called_once()


def test_inspect_project_registers_registry(app, registry_cls, nav):
    # Given
    registry = registry_cls.return_value

    # When
    nav._inspect_project(app)

    # Then
    assert nav._registry is registry


def test_inspect_project_uses_registry(app, registry_cls, nav):
    # Given
    registry = registry_cls.return_value

    # When
    nav._inspect_project(app)

    # Then
    registry.inspect_app.assert_called_once_with(app)


@pytest.fixture
def nav_before_init(nav):
    # Given
    nav._inspect_project = MagicMock()
    nav._build_navigation = MagicMock()
    nav._build_menus = MagicMock()
    nav._menus = MagicMock()
    return nav


def test_init_app_inspects_project(app, nav_before_init):
    # Given
    nav = nav_before_init

    # When
    nav.init_app(app)

    # Then
    nav._inspect_project.assert_called_once_with(app)


def test_init_app_builds_navigation(app, nav_before_init):
    # Given
    nav = nav_before_init

    # When
    nav.init_app(app)

    # Then
    nav._build_navigation.assert_called_once()


def test_init_app_builds_menus(app, nav_before_init):
    # Given
    nav = nav_before_init

    # When
    nav.init_app(app)

    # Then
    nav._build_menus.assert_called_once()


def test_init_app_registers_menus_into_jinja_env(app, nav_before_init):
    # Given
    nav = nav_before_init

    # When
    nav.init_app(app)

    # Then
    assert app.jinja_env.globals["menus"] == nav._menus
