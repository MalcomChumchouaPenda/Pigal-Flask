import sys
import pytest
from unittest.mock import MagicMock
from pigal_flask.mixins.creation import ProjectLoaderMixin
from pigal_flask.exceptions import InvalidProjectStructure


# ----------------------------------------------------
#  PROJECT DIR IDENTIFICATION
# ----------------------------------------------------


@pytest.fixture
def mixin():
    # Given
    return ProjectLoaderMixin()


@pytest.fixture
def project_dir(tmp_path_factory, monkeypatch):
    # Given
    project_dir = tmp_path_factory.mktemp("fake")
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
def test_init_project_dir_stores_found_project_dir(mixin, project_dir, filename):
    # Given
    (project_dir / "app").mkdir()
    (project_dir / "domains/auth").mkdir(parents=True)
    (project_dir / "domains/home").mkdir(parents=True)
    filename = str(project_dir / filename)
    app = MagicMock(root_path=filename)

    # When
    mixin.init_project_dir(app)

    # Then
    assert mixin.project_dir == str(project_dir)


@pytest.mark.parametrize(
    "expected",
    [
        "app",
        "domains",
        "domains/auth",
        "domains/home",
    ],
)
def test_init_project_dir_raises_error_when_missing(mixin, project_dir, expected):
    # Given
    filename = str(project_dir / "__init__.py")
    app = MagicMock(root_path=filename)

    # When / Then
    match_ = f"'{expected}' directory is required but not found"
    with pytest.raises(InvalidProjectStructure, match=match_):
        mixin.init_project_dir(app)


# ----------------------------------------------------
#  DOMAINS LOADING
# ----------------------------------------------------


@pytest.fixture
def mixin_with_project_dir(mixin, project_dir):
    # Given
    mixin.project_dir = str(project_dir)
    return mixin, project_dir


def test_load_domain_modules_imports_matching_python_modules(mixin_with_project_dir):
    # Given
    mixin, project_dir = mixin_with_project_dir
    (project_dir / "domains/demo").mkdir(parents=True)
    (project_dir / "domains/demo/any.py").touch()
    (project_dir / "domains/demo/other.py").touch()

    # When
    mixin.load_domain_modules("domains.*/any")

    # Then
    assert "domains.demo.any" in sys.modules
    assert "domains.demo.other" not in sys.modules


def test_load_domain_modules_imports_matching_python_packages(mixin_with_project_dir):
    # Given
    mixin, project_dir = mixin_with_project_dir
    (project_dir / "domains/demo/any").mkdir(parents=True)
    (project_dir / "domains/demo/any/__init__.py").touch()
    (project_dir / "domains/demo/any/some.py").touch()

    # When
    mixin.load_domain_modules("domains.*/any")

    # Then
    assert "domains.demo.any" in sys.modules
    assert "domains.demo.any.some" not in sys.modules


def test_load_domain_modules_ignores_private_domains(mixin_with_project_dir):
    # Given
    mixin, project_dir = mixin_with_project_dir
    (project_dir / "domains/_demo1").mkdir(parents=True)
    (project_dir / "domains/_demo1/any.py").touch()
    (project_dir / "domains/_demo2/any").mkdir(parents=True)
    (project_dir / "domains/_demo2/any/__init__.py").touch()

    # When
    mixin.load_domain_modules("domains.*/any")

    # Then
    assert "domains._demo1.any" not in sys.modules
    assert "domains._demo2.any2" not in sys.modules


def test_load_domain_modules_returns_import_names(mixin_with_project_dir):
    # Given
    mixin, project_dir = mixin_with_project_dir
    (project_dir / "domains/demo").mkdir(parents=True)
    (project_dir / "domains/demo/any.py").touch()

    # When
    names = mixin.load_domain_modules("domains.*/any")

    # Then
    assert names == ["domains.demo.any"]


# ----------------------------------------------------
#  DOMAINS SEARCH
# ----------------------------------------------------


def test_find_domain_names_returns_module_names(mixin_with_project_dir):
    # Given
    mixin, project_dir = mixin_with_project_dir
    (project_dir / "domains/demo").mkdir(parents=True)
    (project_dir / "domains/demo/any.py").touch()

    # When
    names = mixin.find_domain_names()

    # Then
    assert names == ["demo"]


def test_find_domain_names_ignores_private_domains(mixin_with_project_dir):
    # Given
    mixin, project_dir = mixin_with_project_dir
    (project_dir / "domains/_demo1").mkdir(parents=True)
    (project_dir / "domains/_demo1/any.py").touch()
    (project_dir / "domains/_demo2/any").mkdir(parents=True)
    (project_dir / "domains/_demo2/any/__init__.py").touch()

    # When
    names = mixin.find_domain_names()

    # Then
    assert names == []


def test_find_domain_names_doesnt_import_packages(mixin_with_project_dir):
    # Given
    mixin, project_dir = mixin_with_project_dir
    (project_dir / "domains/demo").mkdir(parents=True)
    (project_dir / "domains/demo/any.py").touch()

    # When
    mixin.find_domain_names()

    # Then
    assert "domains.demo" not in sys.modules
    assert "domains.demo.any" not in sys.modules


# ----------------------------------------------------
#  INSTANCES SEARCH
# ----------------------------------------------------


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
def test_find_instances_returns_matching_instances(mixin_with_project_dir):
    # Given
    mixin, project_dir = mixin_with_project_dir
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
    result = mixin.find_instances("domains.*/any", MockService)

    # Then
    assert len(result) == 1
    assert isinstance(result[0], MockService)


@pytest.mark.usefixtures("mock_classes")
def test_find_instances_ignores_private_domains(mixin_with_project_dir):
    # Given
    mixin, project_dir = mixin_with_project_dir
    (project_dir / "domains/_demo").mkdir(parents=True)
    (project_dir / "domains/_demo/any.py").write_text(
        """
        \nfrom mock_classes import MockService
        \nclass UserService(MockService):pass
        \nuser_service = UserService()
        """
    )

    # When
    result = mixin.find_instances("domains.*/any", MockService)

    # Then
    assert len(result) == 0


# ----------------------------------------------------
#  SUBCLASSES SEARCH
# ----------------------------------------------------


@pytest.mark.usefixtures("mock_classes")
def test_find_subclasses_returns_matching_subclasses(mixin_with_project_dir):
    # Given
    mixin, project_dir = mixin_with_project_dir
    (project_dir / "domains/demo").mkdir(parents=True)
    (project_dir / "domains/demo/any.py").write_text(
        """
        \nfrom mock_classes import MockService
        \nclass UserService(MockService):pass
        \nclass OtherService:pass
        """
    )

    # When
    result = mixin.find_subclasses("domains.*/any", MockService)

    # Then
    assert len(result) == 1
    assert issubclass(result[0], MockService)


@pytest.mark.usefixtures("mock_classes")
def test_find_subclasses_ignores_private_domains(mixin_with_project_dir):
    # Given
    mixin, project_dir = mixin_with_project_dir
    (project_dir / "domains/_demo").mkdir(parents=True)
    (project_dir / "domains/_demo/any.py").write_text(
        """
        \nfrom mock_classes import MockService
        \nclass UserService(MockService):pass
        """
    )

    # When
    result = mixin.find_subclasses("domains.*/any", MockService)

    # Then
    assert len(result) == 0
