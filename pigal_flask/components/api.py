from abc import abstractmethod
from blinker import ANY
from flask_restx import Namespace
from ..mixins import RBACAccessControllerMixin, NameProviderMixin, ProjectLoaderMixin, AuthorizationMixin, AuthenticationMixin


class APINamespace(RBACAccessControllerMixin, NameProviderMixin, Namespace):

    def __init__(self, name, *args, **kwargs):
        kwargs.setdefault("path", "/" + self.to_kebab_case(name))
        super().__init__(name, *args, **kwargs)
        self.init_protection("api")


class APIService:

    def publish(self, signal, **kwargs):
        return signal.send(self, **kwargs)

    def subscribe(self, signal, receiver, *, sender=ANY, weak=False):
        signal.connect(receiver, sender=sender, weak=weak)
        return receiver

    def unsubscribe(self, signal, receiver, *, sender=ANY):
        return signal.disconnect(receiver, sender=sender)


class APISecurity(AuthenticationMixin, AuthorizationMixin, ProjectLoaderMixin):

    @abstractmethod
    def init_security_options(self, options):
        pass

