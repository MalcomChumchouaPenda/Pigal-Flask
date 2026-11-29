import os
import re
import inspect
import importlib
from pathlib import Path
from functools import partial, wraps
from abc import ABC, abstractmethod

from flask import Blueprint, render_template
from flask_restx import Namespace


class UI(Blueprint):
    """A Web User Interface for a module.

    This is a extended Flask Blueprint whose name and url_prefix are automatically generated.
    It is automatically detected during app loading. It is required for web routing.

    Parameters:
        import_name: import_name of views.py

    """

    def __init__(self, import_name, jinja_extensions=[".html", ".jinja"]):
        name = self._generate_name(import_name)
        template_dir, static_dir = self._generate_assets_dirs(import_name)
        self.jinja_extensions = jinja_extensions
        self.deferred_rules = []
        self.rbac = None
        super().__init__(
            name,
            import_name,
            static_folder=static_dir,
            static_url_path="../static",
            template_folder=template_dir,
        )

    def _generate_name(self, import_name):
        names = re.findall(r"modules\.(\S+)\.views", import_name)
        return names[0]

    def _generate_assets_dirs(self, import_name):
        spec = importlib.util.find_spec(import_name)
        if spec and spec.origin:
            routes_path = spec.origin
            root_dir = os.path.dirname(routes_path)
            static_folder = os.path.join(root_dir, "static")
            template_folder = os.path.join(root_dir, "templates")
            return template_folder, static_folder
        return None, None

    def route(self, rule, **options):
        def decorator(wrapped):
            if inspect.isclass(wrapped):
                view_func = wrapped.as_view(wrapped.__name__)
                self.add_url_rule(rule, view_func=view_func, **options)
            else:
                self.add_url_rule(rule, view_func=wrapped, **options)
            self.deferred_rules.append(rule)
            return wrapped

        return decorator

    def scan_pages(self):
        root_dir = os.path.dirname(self.static_folder)
        pages_dir = Path(os.path.join(root_dir, "templates"))
        for file in sorted(pages_dir.rglob("*")):
            if file.suffix not in self.jinja_extensions:
                continue
            template = file.relative_to(pages_dir).as_posix()
            rule = self._template_to_rule(template)
            if rule not in self.deferred_rules:
                view_func = partial(self.show_page, template)
                self.add_url_rule(rule, "show_page", view_func, strict_slashes=False)

    def show_page(self, page, **kwargs):
        return render_template(page, **kwargs)

    def _template_to_rule(self, template):
        rule, _ = os.path.splitext(template)
        rule = re.sub(f"^{self.name}/", "", rule)
        rule = re.sub(r"index", "", rule)
        rule = re.sub(
            r"\[([a-zA-Z_][a-zA-Z0-9_]*)\]",
            r"<\1>",
            rule,
        )
        rule = re.sub(r"home", "", rule)
        if rule.endswith("/"):
            rule = rule[:-1]
        if not rule.startswith("/"):
            rule = "/" + rule
        return rule

    def login_required(self, func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not self.rbac.is_authenticated():
                return self.rbac.on_unauthenticated()
            return func(*args, **kwargs)

        return wrapper

    def roles_accepted(self, *roles):
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                if not self.rbac.is_authenticated():
                    return self.rbac.on_unauthenticated()
                if not self.rbac.has_roles(*roles):
                    return self.rbac.on_unauthorized()
                return func(*args, **kwargs)

            return wrapper

        return decorator


class API(Namespace):

    def __init__(self, import_name):
        name = re.findall(r"\.([A-Za-z0-9_]+)\.resources$", import_name)[-1]
        name += "_v0"
        super().__init__(name, description=f"{name} Rest-Full API")
        self.import_name = import_name

    def model(self, name, *args, **kwargs):
        args = list(args)
        args.insert(0, f"{self.name}.{name}")
        return super().model(*args, **kwargs)


class RBAC(ABC):

    @abstractmethod
    def is_authenticated(self):
        """Determine whether the current user is authenticated."""

    @abstractmethod
    def has_roles(self, *roles):
        """Determine whether the current user has at least one role."""

    @abstractmethod
    def on_unauthenticated(self):
        """Handle an unauthorized access attempt (authentification required)."""

    @abstractmethod
    def on_unauthorized(self):
        """Handle an unauthorized access attempt (insufficient permissions)."""
