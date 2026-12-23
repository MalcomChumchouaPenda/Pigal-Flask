import os
import importlib
import re
from pathlib import Path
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


def to_import_path(path, root):
    path = Path(path)
    root = Path(root)
    relative = path.relative_to(root)
    if relative.name == "__init__.py":
        relative = relative.parent
    else:
        relative = relative.with_suffix("")
    return ".".join(relative.parts)


def is_public_module(path, root):
    relative = path.relative_to(root)
    parts = relative.parts
    return all(not part.startswith("_") for part in parts if part != "__init__.py")


def check_config(required, config, exception_cls):
    missing = []
    for name in required:
        if name not in config:
            missing.append(f"'{name}' is missing in app.config")
    if len(missing) > 0:
        raise exception_cls("\n".join(missing))
