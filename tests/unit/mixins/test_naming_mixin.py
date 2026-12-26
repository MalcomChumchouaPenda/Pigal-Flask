import pytest
from pigal_flask.mixins import NamingMixin


@pytest.mark.parametrize(
    "name, expected",
    [
        ("my_module", "MyModule"),
        ("user", "User"),
        ("user_management", "UserManagement"),
    ],
)
def test_to_camel_case(name, expected):
    assert NamingMixin.to_camel_case(name) == expected


@pytest.mark.parametrize(
    "name, expected",
    [
        ("my_module", "my-module"),
        ("user", "user"),
        ("user_management", "user-management"),
    ],
)
def test_to_kebab_case(name, expected):
    assert NamingMixin.to_kebab_case(name) == expected
