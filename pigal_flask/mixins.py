import re
from functools import wraps
from abc import ABC, abstractmethod
from flask import current_app
from .exceptions import InvalidAppConfig


class DBSecurityMixin(ABC):

    @abstractmethod
    def init_store(self, path, key):
        """Check is user is authenticated"""

    @abstractmethod
    def load_store(self):
        """Check is user is authenticated"""

    @abstractmethod
    def save_store(self, data):
        """Check is user is authenticated"""

    @abstractmethod
    def get_current_user(self):
        """Check is user is authenticated"""

    @abstractmethod
    def create_user(self, identifier, password):
        """Check is user is authenticated"""

    @abstractmethod
    def login(self, identifier, password):
        """Check is user is authenticated"""

    @abstractmethod
    def logout(self):
        """Check is user is authenticated"""

    @abstractmethod
    def is_authenticated(self, user):
        """Check is user is authenticated"""

    @abstractmethod
    def has_authenticated_user(self):
        """Check is user is authenticated"""


class RBACServiceMixin(ABC):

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

    def init_error_handlers(self):
        self._unauthenticated_handler = None
        self._access_denied_handler = None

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

    def init_protection(self, error_handler_id):
        self.rbac_error_handler_id = error_handler_id

    def require_login(self, func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            extensions = current_app.extensions
            rbac = extensions["rbac"]
            user = rbac.get_current_user()
            if not rbac.is_authenticated(user):
                error_handler = extensions[self.rbac_error_handler_id]
                return error_handler.handle_unauthenticated()
            return func(*args, **kwargs)

        wrapper._login_required = True
        return wrapper

    def accept_roles(self, *roles):
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                extensions = current_app.extensions
                rbac = extensions["rbac"]
                user = rbac.get_current_user()
                if not rbac.is_authenticated(user):
                    error_handler = extensions[self.rbac_error_handler_id]
                    return error_handler.handle_unauthenticated()
                if not rbac.has_roles(user, *roles):
                    error_handler = extensions[self.rbac_error_handler_id]
                    return error_handler.handle_access_denied()
                return func(*args, **kwargs)

            wrapper._accepted_roles = list(roles)
            return wrapper

        return decorator

    def accept_permissions(self, *permissions):
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                extensions = current_app.extensions
                rbac = extensions["rbac"]
                user = rbac.get_current_user()
                if not rbac.is_authenticated(user):
                    error_handler = extensions[self.rbac_error_handler_id]
                    return error_handler.handle_unauthenticated()
                if not rbac.has_permissions(user, *permissions):
                    error_handler = extensions[self.rbac_error_handler_id]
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


class UserServiceMixin(ABC):

    @abstractmethod
    def create_user(self, userid, password, **kwargs):
        pass

    @abstractmethod
    def delete_user(self, userid):
        pass

    @abstractmethod
    def get_user(self, userid):
        pass

    @abstractmethod
    def edit_user(self, userid, **kwargs):
        pass

    @abstractmethod
    def change_password(self, userid, password):
        pass


class RoleServiceMixin(ABC):

    @abstractmethod
    def create_role(self, name, **kwargs):
        pass

    @abstractmethod
    def get_role(self, name):
        pass

    @abstractmethod
    def delete_role(self, name):
        pass

    @abstractmethod
    def edit_role(self, name, **kwargs):
        pass

    @abstractmethod
    def assign_role(self, user, role_name):
        pass

    @abstractmethod
    def revoke_role(self, user, role_name):
        pass


class AuthenticationServiceMixin(ABC):

    @abstractmethod
    def login(self, credentials):
        pass

    @abstractmethod
    def logout(self):
        pass

    @abstractmethod
    def get_current_user(self):
        pass

    @abstractmethod
    def is_authenticated(self, userid):
        pass

    def has_authenticated_user(self):
        user = self.get_current_user()
        return self.is_authenticated(user)


class AuthorizationServiceMixin(ABC):

    @abstractmethod
    def has_role(self, user, role):
        pass

    @abstractmethod
    def has_permission(self, user, permission):
        pass

    def has_roles(self, user, *roles):
        method = self.has_role
        for role in roles:
            if method(user, role):
                return True
        return False

    def has_permissions(self, user, *permissions):
        method = self.has_permission
        for permission in permissions:
            if method(user, permission):
                return True
        return False
