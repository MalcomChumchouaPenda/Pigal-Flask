import sys
import pytest
from pigal_flask.components.app import AppRegistry
from pigal_flask.exceptions import InvalidProjectStructure


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def project_dir(tmp_path_factory, monkeypatch):
    # Given
    project_dir = tmp_path_factory.mktemp("fake")
    (project_dir / "app").mkdir()
    (project_dir / "domains/auth").mkdir(parents=True)
    (project_dir / "domains/home").mkdir(parents=True)
    monkeypatch.syspath_prepend(str(project_dir))
    yield project_dir
    for name in list(sys.modules):
        if name.startswith("domains"):
            sys.modules.pop(name)


@pytest.mark.parametrize(
    "filename",
    [
        "app.py",
        "app/__init__.py",
        "app/somefile.py",
    ],
)
def test_autodetects_project_dir(filename, project_dir):
    # Given
    filename = str(project_dir / filename)
    registry = AppRegistry(filename)

    # Then
    assert registry.project_dir == str(project_dir)


@pytest.mark.parametrize(
    "expected",
    [
        "app",
        "domains",
        "domains/auth",
        "domains/home",
    ],
)
def test_raises_error_when_dir_missing(tmp_path_factory, expected):
    # Given
    project_dir = tmp_path_factory.mktemp("fake")
    filename = project_dir / "__init__.py"
    filename.touch()

    # Then
    match_ = f"'{expected}' directory is required but not found"
    with pytest.raises(InvalidProjectStructure, match=match_):
        AppRegistry(str(filename))


# ----------------------------------------------------
#  BEHAVIORS
# ----------------------------------------------------


@pytest.fixture
def registry(project_dir):
    # Given
    filename = project_dir / "app/__init__.py"
    filename.touch()
    return AppRegistry(str(filename))


def test_load_domains_imports_appropriate_python_domains(project_dir, registry):
    # Given
    (project_dir / "domains/demo").mkdir(parents=True)
    (project_dir / "domains/demo/any.py").touch()
    (project_dir / "domains/demo/other.py").touch()

    # When
    registry.load_domains("domains.*/any")

    # Then
    assert "domains.demo.any" in sys.modules
    assert "domains.demo.other" not in sys.modules


def test_load_domains_imports_appropriate_python_packages(project_dir, registry):
    # Given
    (project_dir / "domains/demo/any").mkdir(parents=True)
    (project_dir / "domains/demo/any/__init__.py").touch()
    (project_dir / "domains/demo/any/some.py").touch()

    # When
    registry.load_domains("domains.*/any")

    # Then
    assert "domains.demo.any" in sys.modules
    assert "domains.demo.any.some" not in sys.modules


def test_load_domains_ignores_private_domains(project_dir, registry):
    # Given
    (project_dir / "domains/_demo1").mkdir(parents=True)
    (project_dir / "domains/_demo1/any.py").touch()
    (project_dir / "domains/_demo2/any").mkdir(parents=True)
    (project_dir / "domains/_demo2/any/__init__.py").touch()

    # When
    registry.load_domains("domains.*/any")

    # Then
    assert "domains._demo1.any" not in sys.modules
    assert "domains._demo2.any2" not in sys.modules


def test_load_domains_returns_module_names(project_dir, registry):
    # Given
    (project_dir / "domains/demo").mkdir(parents=True)
    (project_dir / "domains/demo/any.py").touch()

    # When
    names = registry.load_domains("domains.*/any")

    # Then
    assert names == ["domains.demo.any"]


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
    (project_dir / "domains/demo").mkdir(parents=True)
    (project_dir / "domains/demo/any.py").write_text(
        """
        \nfrom mock_classes import MockService
        \nclass UserService(MockService):pass
        \nuser_service = UserService()
        \nother_service = object()
        """
    )

    # When
    result = registry.find_instances("domains.*/any", MockService)

    # Then
    assert len(result) == 1
    assert isinstance(result[0], MockService)


@pytest.mark.usefixtures("mock_classes")
def test_find_instances_ignores_private_domains(project_dir, registry):
    # Given
    (project_dir / "domains/_demo").mkdir(parents=True)
    (project_dir / "domains/_demo/any.py").write_text(
        """
        \nfrom mock_classes import MockService
        \nclass UserService(MockService):pass
        \nuser_service = UserService()
        """
    )

    # When
    result = registry.find_instances("domains.*/any", MockService)

    # Then
    assert len(result) == 0


@pytest.mark.usefixtures("mock_classes")
def test_find_subclasses_returns_appropriate_subclasses(project_dir, registry):
    # Given
    (project_dir / "domains/demo").mkdir(parents=True)
    (project_dir / "domains/demo/any.py").write_text(
        """
        \nfrom mock_classes import MockService
        \nclass UserService(MockService):pass
        \nclass OtherService:pass
        """
    )

    # When
    result = registry.find_subclasses("domains.*/any", MockService)

    # Then
    assert len(result) == 1
    assert issubclass(result[0], MockService)


@pytest.mark.usefixtures("mock_classes")
def test_find_subclasses_ignores_private_domains(project_dir, registry):
    # Given
    (project_dir / "domains/_demo").mkdir(parents=True)
    (project_dir / "domains/_demo/any.py").write_text(
        """
        \nfrom mock_classes import MockService
        \nclass UserService(MockService):pass
        """
    )

    # When
    result = registry.find_subclasses("domains.*/any", MockService)

    # Then
    assert len(result) == 0
