import pytest
from click.testing import CliRunner
from pigal_flask.commands import create_domain


@pytest.fixture(scope="module")
def project_dir(tmp_path_factory):
    # Given
    project_dir = tmp_path_factory.mktemp("test")
    (project_dir / "app").mkdir(parents=True)
    (project_dir / "domains").mkdir()
    return project_dir


@pytest.fixture(scope="module")
def module_factory(tmp_path_factory, change_dir):
    runner = CliRunner()

    def create(directory, *args):
        project_dir = tmp_path_factory.mktemp("test")
        (project_dir / "app").mkdir(parents=True)
        (project_dir / "domains").mkdir()
        with change_dir(project_dir):
            result = runner.invoke(create_domain, [directory] + list(args))
            traceback = f"Output: {result.output}\nException: {result.exception!r}"
            assert result.exit_code == 0, traceback
        return project_dir / "domains" / directory

    return create


@pytest.fixture(scope="module")
def basic_module(module_factory):
    # Given
    return module_factory("my_domain")


def test_creates_expected_structure_with_basic_template(basic_module):
    # Then
    assert (basic_module / "static").is_dir()
    assert (basic_module / "templates/my_domain").is_dir()
    assert (basic_module / "navigation.py").is_file()
    assert (basic_module / "pages.py").is_file()


def test_generates_pages_with_basic_template(basic_module):
    # When
    code = (basic_module / "pages.py").read_text()

    # Then
    assert "from app.extensions import ui" in code
    assert 'bp = ui.Blueprint("my_domain", __name__)' in code


def test_generates_navigation_with_basic_template(basic_module):
    # When
    code = (basic_module / "navigation.py").read_text()

    # Then
    assert 'label="MyDomain"' in code


def test_generates_navigation_with_custom_name(module_factory):
    # When
    basic_module = module_factory("my_domain", "--name", "MyCustomDomain")
    code = (basic_module / "navigation.py").read_text()

    # Then
    assert 'label="MyCustomDomain"' in code


@pytest.fixture(scope="module")
def standard_module(module_factory):
    # Given
    return module_factory("my_domain", "--template", "standard")


def test_creates_expected_structure_with_standard_template(standard_module):
    # Then
    assert (standard_module / "static").is_dir()
    assert (standard_module / "templates/my_domain").is_dir()
    assert (standard_module / "navigation.py").is_file()
    assert (standard_module / "pages.py").is_file()
    assert (standard_module / "admin.py").is_file()
    assert (standard_module / "models.py").is_file()
    assert (standard_module / "defaults.py").is_file()


def test_generates_pages_with_standard_template(standard_module):
    # When
    code = (standard_module / "pages.py").read_text()

    # Then
    assert "from app.extensions import ui" in code
    assert 'bp = ui.Blueprint("my_domain", __name__)' in code
    assert '@bp.get("/")' in code
    assert '@bp.get("/items")' in code
    assert '@bp.get("/items/<int:item_id>")' in code
    assert '@bp.route("/items/create", methods=["GET", "POST"])' in code
    assert '@bp.route("/items/<int:item_id>/edit", methods=["GET", "POST"])' in code
    assert '@bp.post("/items/<int:item_id>/delete")' in code


def test_generates_models_with_standard_template(standard_module):
    # When
    code = (standard_module / "models.py").read_text()

    # Then
    assert "from app.extensions import db" in code
    assert "class Item(db.Model):" in code
    assert "id = db.Column(db.Integer, primary_key=True)" in code
    assert "title = db.Column(db.String(120), nullable=False)" in code


@pytest.fixture(scope="module")
def api_module(module_factory):
    # Given
    return module_factory("my_domain", "--template", "api")


def test_creates_expected_structure_with_api_template(api_module):
    # Then
    assert (api_module / "static").is_dir()
    assert (api_module / "templates/my_domain").is_dir()
    assert (api_module / "resources.py").is_file()
    assert (api_module / "models.py").is_file()


def test_generates_resources_with_api_template(api_module):
    # When
    code = (api_module / "resources.py").read_text()

    # Then
    assert "from app.extensions import api" in code
    assert 'ns = api.Namespace("my_domain")' in code


def test_generates_models_with_api_template(api_module):
    # When
    code = (api_module / "models.py").read_text()

    # Then
    assert "from app.extensions import db" in code
    assert "class Item(db.Model):" in code
    assert "id = db.Column(db.Integer, primary_key=True)" in code
    assert "title = db.Column(db.String(120), nullable=False)" in code


@pytest.fixture(scope="module")
def full_module(module_factory):
    # Given
    return module_factory("my_domain", "--template", "full")


def test_creates_expected_structure_with_full_template(full_module):
    # Then
    assert (full_module / "static").is_dir()
    assert (full_module / "templates/my_domain").is_dir()
    assert (full_module / "admin.py").is_file()
    assert (full_module / "models.py").is_file()
    assert (full_module / "navigation.py").is_file()
    assert (full_module / "pages.py").is_file()
    assert (full_module / "resources.py").is_file()
    assert (full_module / "services.py").is_file()
    assert (full_module / "defaults.py").is_file()


def test_generates_pages_for_full_template(full_module):
    # When
    code = (full_module / "pages.py").read_text()

    # Then
    assert "from app.extensions import ui" in code
    assert 'bp = ui.Blueprint("my_domain", __name__)' in code
    assert '@bp.get("/")' in code
    assert '@bp.get("/items")' in code
    assert '@bp.get("/items/<int:item_id>")' in code
    assert '@bp.route("/items/create", methods=["GET", "POST"])' in code
    assert '@bp.route("/items/<int:item_id>/edit", methods=["GET", "POST"])' in code
    assert '@bp.post("/items/<int:item_id>/delete")' in code


def test_generates_resources_for_full_template(full_module):
    # When
    code = (full_module / "resources.py").read_text()

    # Then
    assert "from app.extensions import api" in code
    assert 'ns = api.Namespace("my_domain")' in code


def test_generates_models_with_full_template(full_module):
    # When
    code = (full_module / "models.py").read_text()

    # Then
    assert "from app.extensions import db" in code
    assert "class Item(db.Model):" in code
    assert "id = db.Column(db.Integer, primary_key=True)" in code
    assert "title = db.Column(db.String(120), nullable=False)" in code


def test_fails_outside_project(tmp_path, monkeypatch):
    # Given
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()

    # When
    result = runner.invoke(create_domain, ["my_domain"])

    # Then
    assert result.exit_code != 0
    assert "create-domain must be executed from project dir" in result.output
