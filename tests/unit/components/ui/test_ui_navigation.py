import pytest
from unittest.mock import MagicMock
from pigal_flask.components.ui import UINavigation


# ----------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_project_loader_mixin():
    # Given
    from pigal_flask.mixins import ProjectLoaderMixin

    # When / Then
    assert issubclass(UINavigation, ProjectLoaderMixin)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def nav():
    # Given
    return UINavigation()


def test_has_private_entries_list(nav):
    # Then
    assert nav._entries == []


def test_has_public_menus_dict(nav):
    # Then
    assert nav.menus == {}


# ----------------------------------------------------
#  MENUS CREATION
# ----------------------------------------------------


def test_add_nav_create_entry_without_parent_and_label(nav):
    # When
    nav.add_nav("sidebar")

    # Then
    assert nav._entries[0]["id"] == "sidebar"
    assert nav._entries[0]["label"] == None
    assert nav._entries[0]["parent"] == None


def test_add_menu_create_entry_with_parent_label(nav):
    # When
    nav.add_menu("users", "sidebar", label="Users")

    # Then
    assert nav._entries[0]["id"] == "users"
    assert nav._entries[0]["label"] == "Users"
    assert nav._entries[0]["parent"] == "sidebar"


# ----------------------------------------------------
#  LINKS CREATION
# ----------------------------------------------------


def test_add_link_creates_entry_with_parent_and_label(nav):
    # When
    nav.add_link(
        "users.index",
        "sidebar",
        label="All users",
        endpoint="users.index",
    )

    # Then
    assert nav._entries[0]["id"] == "users.index"
    assert nav._entries[0]["label"] == "All users"
    assert nav._entries[0]["parent"] == "sidebar"


def test_add_link_can_create_entry_with_endpoint(nav):
    # When
    nav.add_link(
        "users.index",
        "sidebar",
        label="All users",
        endpoint="users.index",
    )

    # Then
    assert nav._entries[0]["url"] == None
    assert nav._entries[0]["endpoint"] == "users.index"


def test_add_link_can_create_entry_with_url(nav):
    # When
    nav.add_link(
        "users.index",
        "sidebar",
        label="All users",
        url="/users/all",
    )

    # Then
    assert nav._entries[0]["url"] == "/users/all"
    assert nav._entries[0]["endpoint"] == None


# ----------------------------------------------------
#  NAVIGATION BUILDING
# ----------------------------------------------------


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
    nav.add_nav = MagicMock()

    # When
    nav.build_navigation()

    # Then
    nav.add_nav.assert_any_call(uid)


def test_build_menus_with_empty_entries(nav):
    # Given
    nav._entries = []

    # When
    nav.build_menus()

    # Then
    assert nav.menus == {}


def test_build_menus_with_single_root_menu_entry(nav):
    # Given
    nav._entries = [{"id": "a", "label": "A", "parent": None}]

    # When
    nav.build_menus()

    # Then
    assert nav.menus == {"a": {"id": "a", "label": "A", "children": []}}


def test_build_menus_with_sibling_menu_entries(nav):
    # Given
    nav._entries = [
        {"id": "x", "label": "X", "parent": "y"},
        {"id": "y", "label": "Y", "parent": None},
        {"id": "z", "label": "Z", "parent": "y"},
    ]

    # When
    nav.build_menus()

    # Then
    assert nav.menus["y"]["children"] == [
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
    nav.build_menus()

    # Then
    assert nav.menus["a"]["children"][0]["id"] == "b"
    assert nav.menus["a"]["children"][0]["children"][0]["id"] == "c"


def test_build_menus_with_link_entries(nav):
    # Given
    nav._entries = [
        {"id": "x", "label": "X", "parent": None},
        {"id": "y", "label": "Y", "url": "/y", "endpoint": None, "parent": "x"},
        {"id": "z", "label": "Z", "url": None, "endpoint": "demo.z", "parent": "x"},
    ]

    # When
    nav.build_menus()

    # Then
    assert nav.menus["x"]["children"] == [
        {"id": "y", "label": "Y", "url": "/y", "endpoint": None},
        {"id": "z", "label": "Z", "url": None, "endpoint": "demo.z"},
    ]


# ----------------------------------------------------
#  ENDPOINT ACCESS
# ----------------------------------------------------


@pytest.fixture
def current_app(monkeypatch):
    # Given
    mock_app = MagicMock()
    monkeypatch.setattr("pigal_flask.components.ui.current_app", mock_app)
    return mock_app


@pytest.fixture
def api(current_app):
    # Given
    api = MagicMock()
    current_app.extensions = {"api": api}
    return api


def test_can_access_endpoint_returns_true_by_default(nav, current_app):
    # Given
    user = MagicMock()
    view = lambda: True
    current_app.view_functions = {"any.page": view}

    # When
    result = nav.can_access_endpoint("any.page", user)

    # Then
    assert result is True


def test_can_access_endpoint_checks_login_required(nav, current_app, api):
    # Given
    user = MagicMock()
    view = lambda: True
    view._login_required = True
    current_app.view_functions = {"any.page": view}

    # When
    result = nav.can_access_endpoint("any.page", user)

    # Then
    api.authentication.is_authenticated.assert_called_with(user)
    assert api.authentication.is_authenticated.return_value is result


def test_can_access_endpoint_checks_accepted_roles(nav, current_app, api):
    # Given
    user = MagicMock()
    view = lambda: True
    view._accepted_roles = ["admin", "user"]
    current_app.view_functions = {"any.page": view}

    # When
    result = nav.can_access_endpoint("any.page", user)

    # Then
    api.authorization.has_roles.assert_called_with(user, "admin", "user")
    assert api.authorization.has_roles.return_value is result


def test_can_access_endpoint_checks_accepted_permissions(nav, current_app, api):
    # Given
    user = MagicMock()
    view = lambda: True
    view._accepted_permissions = ["some.do"]
    current_app.view_functions = {"any.page": view}

    # When
    result = nav.can_access_endpoint("any.page", user)

    # Then
    api.authorization.has_permissions.assert_called_with(user, "some.do")
    assert api.authorization.has_permissions.return_value is result


def test_can_access_url_searchs_mapping_endpoint(nav, current_app):
    # Given
    user = MagicMock()
    adapter = MagicMock()
    endpoint, values = object(), object()
    current_app.url_map.bind.return_value = adapter
    adapter.match.return_value = endpoint, values
    nav.can_access_endpoint = MagicMock()

    # When
    nav.can_access_url("/page", user)

    # Then
    current_app.url_map.bind.assert_called_with("localhost")
    adapter.match.assert_called_with("/page")


def test_can_access_url_calls_can_access_endpoint(nav, current_app):
    # Given
    user = MagicMock()
    adapter = MagicMock()
    endpoint, values = object(), object()
    current_app.url_map.bind.return_value = adapter
    adapter.match.return_value = endpoint, values
    nav.can_access_endpoint = MagicMock()

    # When
    result = nav.can_access_url("/page", user)

    # Then
    nav.can_access_endpoint.assert_called_with(endpoint, user)
    assert nav.can_access_endpoint.return_value is result


# ----------------------------------------------------
#  MENU VISIBILITY
# ----------------------------------------------------


@pytest.fixture
def menus_with_endpoints():
    # Given
    return {
        "a": {
            "id": "a",
            "label": "A",
            "children": [
                {"id": "x", "label": "X", "url": None, "endpoint": "demo.x"},
                {
                    "id": "b",
                    "label": "B",
                    "children": [
                        {"id": "y", "label": "Y", "url": None, "endpoint": "demo.y"},
                        {"id": "z", "label": "Z", "url": None, "endpoint": "demo.z"},
                    ],
                },
            ],
        }
    }


def test_visible_menus_checks_endpoint_access_with_current_user(
    nav,
    api,
    menus_with_endpoints,
):
    # Given
    user = MagicMock()
    api.authentication.get_current_user.return_value = user
    nav.can_access_endpoint = MagicMock()
    nav.menus = menus_with_endpoints

    # When
    nav.visible_menus("a")

    # Then
    nav.can_access_endpoint.assert_any_call("demo.x", user)
    nav.can_access_endpoint.assert_any_call("demo.y", user)
    nav.can_access_endpoint.assert_any_call("demo.z", user)


def test_visible_menus_checks_returns_accessible_links_with_endpoints(
    nav,
    api,
    menus_with_endpoints,
):
    # Given
    user = MagicMock()
    api.authentication.get_current_user.return_value = user
    nav.can_access_endpoint = MagicMock(return_value=True)
    nav.menus = menus_with_endpoints

    # When
    menu = nav.visible_menus("a")

    # Then
    assert len(menu["children"]) == 2
    assert len(menu["children"][1]["children"]) == 2


def test_visible_menus_ignores_unaccessible_links_with_endpoints(
    nav,
    api,
    menus_with_endpoints,
):
    # Given
    user = MagicMock()
    api.authentication.get_current_user.return_value = user
    nav.can_access_endpoint = MagicMock(return_value=False)
    nav.menus = menus_with_endpoints

    # When
    menu = nav.visible_menus("a")

    # Then
    assert len(menu["children"]) == 0


@pytest.fixture
def menus_with_urls():
    # Given
    return {
        "a": {
            "id": "a",
            "label": "A",
            "children": [
                {"id": "x", "label": "X", "endpoint": None, "url": "/x"},
                {
                    "id": "b",
                    "label": "B",
                    "children": [
                        {"id": "y", "label": "Y", "endpoint": None, "url": "/y"},
                        {"id": "z", "label": "Z", "endpoint": None, "url": "/z"},
                    ],
                },
            ],
        }
    }


def test_visible_menus_checks_url_access_with_current_user(
    nav,
    api,
    menus_with_urls,
):
    # Given
    user = MagicMock()
    api.authentication.get_current_user.return_value = user
    nav.can_access_url = MagicMock()
    nav.menus = menus_with_urls

    # When
    nav.visible_menus("a")

    # Then
    nav.can_access_url.assert_any_call("/x", user)
    nav.can_access_url.assert_any_call("/y", user)
    nav.can_access_url.assert_any_call("/z", user)


def test_visible_menus_checks_returns_accessible_links_with_urls(
    nav,
    api,
    menus_with_urls,
):
    # Given
    user = MagicMock()
    api.authentication.get_current_user.return_value = user
    nav.can_access_url = MagicMock(return_value=True)
    nav.menus = menus_with_urls

    # When
    menu = nav.visible_menus("a")

    # Then
    assert len(menu["children"]) == 2
    assert len(menu["children"][1]["children"]) == 2


def test_visible_menus_ignores_unaccessible_links_with_urls(
    nav,
    api,
    menus_with_urls,
):
    # Given
    user = MagicMock()
    api.authentication.get_current_user.return_value = user
    nav.can_access_url = MagicMock(return_value=False)
    nav.menus = menus_with_urls

    # When
    menu = nav.visible_menus("a")

    # Then
    assert len(menu["children"]) == 0


# ----------------------------------------------------
#  APP INITIATORS
# ----------------------------------------------------


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    return app


@pytest.fixture
def nav_before_init(nav):
    # Given
    nav.init_project_dir = MagicMock()
    nav.load_domain_modules = MagicMock()
    nav.build_navigation = MagicMock()
    nav.build_menus = MagicMock()
    return nav


def test_load_project_inits_project_dir(nav_before_init, app):
    # Given
    nav = nav_before_init

    # When
    nav.init_app(app)

    # Then
    nav.init_project_dir.assert_called_with(app)


def test_load_project_loads_navigation_files(nav_before_init, app):
    # Given
    nav = nav_before_init

    # When
    nav.init_app(app)

    # Then
    nav.load_domain_modules.assert_called_with("domains.*/navigation")


def test_init_app_builds_ui_navigation(app, nav_before_init):
    # Given
    nav = nav_before_init

    # When
    nav.init_app(app)

    # Then
    nav.build_navigation.assert_called_once()


def test_init_app_builds_ui_navigation_menus(app, nav_before_init):
    # Given
    nav = nav_before_init

    # When
    nav.init_app(app)

    # Then
    nav.build_menus.assert_called_once()
