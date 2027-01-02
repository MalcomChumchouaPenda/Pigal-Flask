from functools import wraps
from abc import ABC, abstractmethod
from werkzeug.exceptions import HTTPException
from flask import current_app


class HTTPErrorHandlerMixin:

    def init_http_error_handlers(self):
        self._http_exception_handler = None
        self._exception_handler = None

    def http_exception_handler(self, func):
        self._http_exception_handler = func
        return func

    def exception_handler(self, func):
        self._exception_handler = func
        return func

    def register_http_error_handlers(self, app):
        app.register_error_handler(HTTPException, self._http_exception_handler)
        app.register_error_handler(Exception, self._exception_handler)


class RBACErrorHandlerMixin:

    def init_rbac_error_handlers(self):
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


class RBACAccessControllerMixin:

    def init_protection(self, error_handler_id):
        self.rbac_error_handler_id = error_handler_id

    def require_login(self, func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            extensions = current_app.extensions
            security = extensions["api"].security
            user = security.get_current_user()
            if not security.is_authenticated(user):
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
                security = extensions["api"].security
                user = security.get_current_user()
                if not security.is_authenticated(user):
                    error_handler = extensions[self.rbac_error_handler_id]
                    return error_handler.handle_unauthenticated()
                if not security.has_roles(user, *roles):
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
                security = extensions["api"].security
                user = security.get_current_user()
                if not security.is_authenticated(user):
                    error_handler = extensions[self.rbac_error_handler_id]
                    return error_handler.handle_unauthenticated()
                if not security.has_permissions(user, *permissions):
                    error_handler = extensions[self.rbac_error_handler_id]
                    return error_handler.handle_access_denied()
                return func(*args, **kwargs)

            wrapper._accepted_permissions = list(permissions)
            return wrapper

        return decorator


class DBSecurityMixin(ABC):

    #
    # Configuration
    #
    @abstractmethod
    def init_security_options(self, options):
        pass

    #
    # Default users
    #
    @abstractmethod
    def create_default_user(self, user_id, password, **kwargs):
        pass

    #
    # Authentication methods
    #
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
    def is_authenticated(self, user_id):
        pass

    def has_authenticated_user(self):
        user = self.get_current_user()
        return self.is_authenticated(user)


class AppSecurityMixin(ABC):

    #
    # Configuration
    #
    @abstractmethod
    def init_security_options(self, options):
        pass

    #
    # Default users
    #
    @abstractmethod
    def create_default_user(self, user_id, password, **kwargs):
        pass

    #
    # Authentication methods
    #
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
    def is_authenticated(self, user_id):
        pass

    def has_authenticated_user(self):
        user = self.get_current_user()
        return self.is_authenticated(user)

    #
    # Default roles/permissions
    #

    @abstractmethod
    def create_default_role(self, role_id, **kwargs):
        pass

    @abstractmethod
    def create_default_permission(self, permission_id, **kwargs):
        pass

    @abstractmethod
    def assign_default_role(self, user, role):
        pass

    @abstractmethod
    def assign_default_permission(self, user, permission):
        pass

    #
    # Authorization methods
    #

    @abstractmethod
    def has_role(self, user, role_id):
        pass

    @abstractmethod
    def has_permission(self, user, permission):
        pass

    def has_roles(self, user, *role_ids):
        method = self.has_role
        for role_id in role_ids:
            if method(user, role_id):
                return True
        return False

    def has_permissions(self, user, *permissions):
        method = self.has_permission
        for permission in permissions:
            if method(user, permission):
                return True
        return False
