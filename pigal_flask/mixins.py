import re
from functools import wraps
from abc import ABC, abstractmethod
from .exceptions import InvalidAppConfig


class RBACMixin(ABC):

    @abstractmethod
    def get_current_user(self):
        """Check is user is authenticated"""

    @abstractmethod
    def is_authenticated(self, user):
        """Check is user is authenticated"""

    @abstractmethod
    def has_roles(self, user, *roles):
        """Check if user has accepted roles"""

    @abstractmethod
    def has_permissions(self, user, *permissions):
        """Check if user has accepted permissions"""


class RBACErrorHandlerMixin:

    def init_rbac_error_handlers(self):
        self._unauthenticated_handler = None
        self._access_denied_handler = None
        self.rbac = None

    def unauthenticated_handler(self, func):
        self._unauthenticated_handler = func
        return func

    def access_denied_handler(self, func):
        self._access_denied_handler = func
        return func

    def handle_unauthenticated(self):
        return self._unauthenticated_handler()

    def handle_access_denied(self):
        return self._access_denied_handler()


class RBACProtectionMixin:

    def init_rbac_protection(self):
        self.rbac = None
        self.rbac_error_handler = None

    def require_login(self, func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            rbac = self.rbac
            user = rbac.get_current_user()
            if not rbac.is_authenticated(user):
                error_handler = self.rbac_error_handler
                return error_handler.handle_unauthenticated()
            return func(*args, **kwargs)

        wrapper._login_required = True
        return wrapper

    def accept_roles(self, *roles):
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                rbac = self.rbac
                user = rbac.get_current_user()
                if not rbac.is_authenticated(user):
                    error_handler = self.rbac_error_handler
                    return error_handler.handle_unauthenticated()
                if not rbac.has_roles(user, *roles):
                    error_handler = self.rbac_error_handler
                    return error_handler.handle_access_denied()
                return func(*args, **kwargs)

            wrapper._accepted_roles = list(roles)
            return wrapper

        return decorator

    def accept_permissions(self, *permissions):
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                rbac = self.rbac
                user = rbac.get_current_user()
                if not rbac.is_authenticated(user):
                    error_handler = self.rbac_error_handler
                    return error_handler.handle_unauthenticated()
                if not rbac.has_permissions(user, *permissions):
                    error_handler = self.rbac_error_handler
                    return error_handler.handle_access_denied()
                return func(*args, **kwargs)

            wrapper._accepted_permissions = list(permissions)
            return wrapper

        return decorator


class ConfigCheckerMixin:

    required_config = []

    def check_config(self, config):
        missing = []
        for name in self.required_config:
            if name not in config:
                missing.append(f"'{name}' is missing in app.config")
        if len(missing) > 0:
            raise InvalidAppConfig("\n".join(missing))


class NamingMixin:

    @staticmethod
    def to_camel_case(name):
        words = re.split(r"[-_\s]+", name)
        return "".join(word.capitalize() for word in words if word)

    @staticmethod
    def to_kebab_case(name):
        name = re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", name)
        return re.sub(r"[-_\s]+", "-", name).lower()
