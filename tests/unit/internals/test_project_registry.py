import sys
import pytest
from pigal_flask.internals import ProjectRegistry


@pytest.mark.parametrize(
    "filename, expected",
    [
        ("C:/demo/app.py", "C:/demo"),
        ("C:/root/demo/app.py", "C:/root/demo"),
        ("C:/root/demo/app/__init__.py", "C:/root/demo"),
        ("C:/root/demo/app/somefile.py", "C:/root/demo"),
    ],
)
def test_autodetects_project_dir(filename, expected):
    # Given
    registry = ProjectRegistry(filename)

    # Then
    assert registry.project_dir == expected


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
def registry(project_dir):
    # Given
    filename = project_dir / "app/__init__.py"
    filename.touch()
    return ProjectRegistry(str(filename))


def test_load_modules_imports_appropriate_python_modules(project_dir, registry):
    # Given
    (project_dir / "modules/demo").mkdir(parents=True)
    (project_dir / "modules/demo/any.py").touch()
    (project_dir / "modules/demo/other.py").touch()

    # When
    registry.load_modules("modules.*/any")

    # Then
    assert "modules.demo.any" in sys.modules
    assert "modules.demo.other" not in sys.modules


def test_load_modules_imports_appropriate_python_packages(project_dir, registry):
    # Given
    (project_dir / "modules/demo/any").mkdir(parents=True)
    (project_dir / "modules/demo/any/__init__.py").touch()
    (project_dir / "modules/demo/any/some.py").touch()

    # When
    registry.load_modules("modules.*/any")

    # Then
    assert "modules.demo.any" in sys.modules
    assert "modules.demo.any.some" not in sys.modules


def test_load_modules_ignores_private_modules(project_dir, registry):
    # Given
    (project_dir / "modules/_demo1").mkdir(parents=True)
    (project_dir / "modules/_demo1/any.py").touch()
    (project_dir / "modules/_demo2/any").mkdir(parents=True)
    (project_dir / "modules/_demo2/any/__init__.py").touch()

    # When
    registry.load_modules("modules.*/any")

    # Then
    assert "modules._demo1.any" not in sys.modules
    assert "modules._demo2.any2" not in sys.modules


def test_load_modules_returns_module_names(project_dir, registry):
    # Given
    (project_dir / "modules/demo").mkdir(parents=True)
    (project_dir / "modules/demo/any.py").touch()

    # When
    names = registry.load_modules("modules.*/any")

    # Then
    assert names == ["modules.demo.any"]


@pytest.fixture
def mock_classes():
    # Given
    test_module = sys.modules[__name__]
    sys.modules["mock_classes"] = test_module
    yield test_module
    sys.modules.pop("mock_classes", None)


class MockService:
    pass


@pytest.mark.usefixtures("mock_classes")
def test_find_instances_returns_appropriate_instances(project_dir, registry):
    # Given
    (project_dir / "modules/demo").mkdir(parents=True)
    (project_dir / "modules/demo/any.py").write_text(
        """
        \nfrom mock_classes import MockService
        \nclass UserService(MockService):pass
        \nuser_service = UserService()
        \nother_service = object()
        """
    )

    # When
    result = registry.find_instances("modules.*/any", MockService)

    # Then
    assert len(result) == 1
    assert isinstance(result[0], MockService)


@pytest.mark.usefixtures("mock_classes")
def test_find_instances_ignores_private_modules(project_dir, registry):
    # Given
    (project_dir / "modules/_demo").mkdir(parents=True)
    (project_dir / "modules/_demo/any.py").write_text(
        """
        \nfrom mock_classes import MockService
        \nclass UserService(MockService):pass
        \nuser_service = UserService()
        """
    )

    # When
    result = registry.find_instances("modules.*/any", MockService)

    # Then
    assert len(result) == 0


@pytest.mark.usefixtures("mock_classes")
def test_find_subclasses_returns_appropriate_subclasses(project_dir, registry):
    # Given
    (project_dir / "modules/demo").mkdir(parents=True)
    (project_dir / "modules/demo/any.py").write_text(
        """
        \nfrom mock_classes import MockService
        \nclass UserService(MockService):pass
        \nclass OtherService:pass
        """
    )

    # When
    result = registry.find_subclasses("modules.*/any", MockService)

    # Then
    assert len(result) == 1
    assert issubclass(result[0], MockService)


@pytest.mark.usefixtures("mock_classes")
def test_find_subclasses_ignores_private_modules(project_dir, registry):
    # Given
    (project_dir / "modules/_demo").mkdir(parents=True)
    (project_dir / "modules/_demo/any.py").write_text(
        """
        \nfrom mock_classes import MockService
        \nclass UserService(MockService):pass
        """
    )

    # When
    result = registry.find_subclasses("modules.*/any", MockService)

    # Then
    assert len(result) == 0
