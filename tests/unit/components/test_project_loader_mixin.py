from unittest.mock import MagicMock
import pytest
from flask import Flask
from pigal_flask.components import ProjectLoaderMixin


class FakeUI(ProjectLoaderMixin):

    def init_app(self, app):
        self.load_project(app)


class FakeAPI(ProjectLoaderMixin):

    def init_app(self, app):
        self.load_project(app)


@pytest.fixture
def registry_cls(monkeypatch):
    # Given
    registry_cls = MagicMock()
    monkeypatch.setattr("pigal_flask.components.ModuleRegistry", registry_cls)
    return registry_cls


@pytest.fixture
def checker_cls(monkeypatch):
    # Given
    checker_cls = MagicMock()
    monkeypatch.setattr("pigal_flask.components.ProjectChecker", checker_cls)
    return checker_cls


@pytest.fixture
def app():
    # Given
    return Flask("testapp")


@pytest.mark.usefixtures("registry_cls")
def test_load_project_calls_project_checker_only_once(app, checker_cls):
    # Given
    ui = FakeUI()
    api = FakeAPI()

    # When
    ui.load_project(app)
    api.load_project(app)

    # Then
    checker_cls.assert_called_once_with()
    checker_cls.return_value.check_project.assert_called_once_with(app)


@pytest.mark.usefixtures("checker_cls")
def test_load_project_calls_module_registry_only_once(app, registry_cls):
    # Given
    ui = FakeUI()
    api = FakeAPI()

    # When
    ui.load_project(app)
    api.load_project(app)

    # Then
    registry_cls.assert_called_once_with()
    registry_cls.return_value.inspect_app.assert_called_once_with(app)


@pytest.mark.usefixtures("checker_cls")
def test_load_project_returns_same_registry(app, registry_cls):
    # Given
    ui = FakeUI()
    api = FakeAPI()
    registry = registry_cls.return_value

    # When
    ui_registry = ui.load_project(app)
    api_registry = api.load_project(app)

    # Then
    assert ui_registry is registry
    assert ui_registry is api_registry


@pytest.mark.usefixtures("checker_cls")
def test_load_project_isolates_registry_between_apps(registry_cls):
    # Given
    ui = FakeUI()
    app1 = Flask("app1")
    app2 = Flask("app2")
    registry_cls.side_effect = lambda: MagicMock()

    # When
    registry1 = ui.load_project(app1)
    registry2 = ui.load_project(app2)

    # Then
    assert registry_cls.call_count == 2
    assert registry1 is not registry2


@pytest.mark.usefixtures("registry_cls")
def test_load_project_isolates_registry_between_apps(checker_cls):
    # Given
    ui = FakeUI()
    app1 = Flask("app1")
    app2 = Flask("app2")
    checker_cls.side_effect = lambda: MagicMock()

    # When
    ui.load_project(app1)
    ui.load_project(app2)

    # Then
    assert checker_cls.call_count == 2
