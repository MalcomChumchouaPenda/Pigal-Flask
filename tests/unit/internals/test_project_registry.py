import sys
from unittest.mock import MagicMock

import pytest
from pigal_flask.internals import ProjectRegistry


@pytest.fixture
def registry():
    # Given
    return ProjectRegistry()



def test_has_rbac_reference(registry):
    # Then
    assert registry.rbac is None

    
def test_has_project_dir(registry):
    # Then
    assert registry.project_dir is None


def test_has_navigations_dict(registry):
    # Then
    assert registry.navigations == {}



def test_has_pages_dict(registry):
    # Then
    assert registry.pages == {}


def test_has_resources_dict(registry):
    # Then
    assert registry.resources == {}


def test_has_models_dict(registry):
    # Then
    assert registry.models == {}


@pytest.fixture
def project_dir(tmp_path_factory, monkeypatch):
    # Given
    project_dir = tmp_path_factory.mktemp("fake")
    (project_dir / "app").mkdir()
    (project_dir / "modules").mkdir()
    monkeypatch.syspath_prepend(str(project_dir))
    yield project_dir
    for name in list(sys.modules):
        if name.startswith("modules"):
            sys.modules.pop(name)



@pytest.fixture
def app(project_dir):
    # Given
    app = MagicMock()
    app.config = {}
    app.instance_path = str(project_dir / "app/__init__.py")
    return app


def test_inspect_app_registers_auth_rbac(app, project_dir, registry):
    # Given
    app.config["PIGAL_RBAC_CLASS"] = "RBAC"
    (project_dir / "modules/auth").mkdir(parents=True)
    (project_dir / "modules/auth/services.py").write_text("\nclass RBAC:pass")

    # When
    registry.inspect_app(app)

    # Then
    assert isinstance(registry.rbac, sys.modules["modules.auth.services"].RBAC)


def test_inspect_app_sets_project_dir(app, project_dir, registry):
    # When
    registry.inspect_app(app)

    # Then
    assert registry.project_dir == str(project_dir)


def test_inspect_app_registers_module_pages(app, project_dir, registry):
    # Given
    (project_dir / "modules/demo").mkdir(parents=True)
    (project_dir / "modules/demo/pages.py").touch()

    # When
    registry.inspect_app(app)

    # Then
    assert registry.pages["demo"] == sys.modules["modules.demo.pages"]


def test_inspect_app_registers_module_navigations(app, project_dir, registry):
    # Given
    (project_dir / "modules/demo").mkdir(parents=True)
    (project_dir / "modules/demo/navigation.py").touch()

    # When
    registry.inspect_app(app)

    # Then
    assert registry.navigations["demo"] == sys.modules["modules.demo.navigation"]


def test_inspect_app_registers_module_resources(app, project_dir, registry):
    # Given
    (project_dir / "modules/demo").mkdir(parents=True)
    (project_dir / "modules/demo/resources.py").touch()

    # When
    registry.inspect_app(app)

    # Then
    assert registry.resources["demo"] == sys.modules["modules.demo.resources"]


def test_inspect_app_registers_module_models(app, project_dir, registry):
    # Given
    (project_dir / "modules/demo").mkdir(parents=True)
    (project_dir / "modules/demo/models.py").touch()

    # When
    registry.inspect_app(app)

    # Then
    assert registry.models["demo"] == sys.modules["modules.demo.models"]


def test_inspect_app_imports_module_admin(app, project_dir, registry):
    # Given
    (project_dir / "modules/demo").mkdir(parents=True)
    (project_dir / "modules/demo/admin.py").touch()
    (project_dir / "modules/demo/models.py").touch()

    # When
    registry.inspect_app(app)

    # Then
    assert sys.modules["modules.demo.admin"]


def test_inspect_app_ignores_private_module_navigation(app, project_dir, registry):
    # Given
    (project_dir / "modules/_demo").mkdir(parents=True)
    (project_dir / "modules/_demo/navigation.py").touch()

    # When
    registry.inspect_app(app)

    # Then
    assert "modules._demo.navigation" not in sys.modules
    assert "_demo" not in registry.navigations


def test_inspect_app_ignores_private_module_pages(app, project_dir, registry):
    # Given
    (project_dir / "modules/_demo").mkdir(parents=True)
    (project_dir / "modules/_demo/pages.py").touch()

    # When
    registry.inspect_app(app)

    # Then
    assert "modules._demo.pages" not in sys.modules
    assert "_demo" not in registry.pages


def test_inspect_app_ignores_private_module_resources(app, project_dir, registry):
    # Given
    (project_dir / "modules/_demo").mkdir(parents=True)
    (project_dir / "modules/_demo/resources.py").touch()

    # When
    registry.inspect_app(app)

    # Then
    assert "modules._demo.resources" not in sys.modules
    assert "_demo" not in registry.resources


def test_inspect_app_ignores_private_module_models(app, project_dir, registry):
    # Given
    (project_dir / "modules/_demo").mkdir(parents=True)
    (project_dir / "modules/_demo/models.py").touch()

    # When
    registry.inspect_app(app)

    # Then
    assert "modules._demo.models" not in sys.modules
    assert "_demo" not in registry.models
