import os
import importlib
from sqlalchemy.orm import declared_attr
from .exceptions import InvalidProjectConfig, InvalidProjectStructure


def find_key(import_name, near):
    name_parts = import_name.split(".")
    i = name_parts.index(near)
    return name_parts[i - 1]


@declared_attr
def bind_key(cls):
    return find_key(cls.__module__, "models")


@declared_attr
def tablename(cls):
    key = find_key(cls.__module__, "models")
    name = cls.__name__.lower()
    return f"{key}_{name}"


