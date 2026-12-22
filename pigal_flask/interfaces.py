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




