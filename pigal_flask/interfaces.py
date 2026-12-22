from abc import ABC, abstractmethod
    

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
    def on_ui_unauthenticated_user(self):
        """handle UI unauthenticated user"""

    @abstractmethod
    def on_ui_unauthorized_user(self):
        """handle UI unauthorized user"""

    @abstractmethod
    def on_api_unauthenticated_user(self):
        """handle API unauthenticated user"""

    @abstractmethod
    def on_api_unauthorized_user(self):
        """handle API unauthorized user"""


