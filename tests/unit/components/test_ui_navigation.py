import pytest
from unittest.mock import MagicMock
from pigal_flask.components import UINavigation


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
    nav.build_navigation()

    # Then
    nav.add_menu.assert_any_call(uid)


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
