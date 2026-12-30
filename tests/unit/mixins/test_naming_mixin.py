import pytest
from pigal_flask.mixins import NamingMixin


@pytest.mark.parametrize(
    "name, expected",
    [
        ("my_domain", "MyDomain"),
        ("user", "User"),
        ("user_management", "UserManagement"),
    ],
)
def test_to_camel_case(name, expected):
    assert NamingMixin.to_camel_case(name) == expected


@pytest.mark.parametrize(
    "name, expected",
    [
        ("my_domain", "my-domain"),
        ("user", "user"),
        ("user_management", "user-management"),
    ],
)
def test_to_kebab_case(name, expected):
    assert NamingMixin.to_kebab_case(name) == expected



@pytest.mark.parametrize(
    "name, expected",
    [
        ("MyDomain", "my_domain"),
        ("User", "user"),
        ("UserManagement", "user_management"),
    ],
)
def test_to_snake_case(name, expected):
    assert NamingMixin.to_snake_case(name) == expected

    