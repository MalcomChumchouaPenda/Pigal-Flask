import sys
import pytest
from functools import partial
from unittest.mock import MagicMock, sentinel
from flask import Blueprint
import pigal_flask.interfaces as pkg


def test_is_flask_blueprint_sub_class():
    assert issubclass(pkg.UI, Blueprint)


@pytest.fixture
def modules_dir(tmp_path, monkeypatch):
    project_dir = tmp_path / "fake"
    monkeypatch.syspath_prepend(str(project_dir))
    modules_dir = project_dir / "modules"
    modules_dir.mkdir(parents=True)
    return modules_dir


@pytest.fixture
def demo_dir(modules_dir):
    demo_dir = modules_dir / "demo"
    pages_dir = demo_dir / "templates/demo"
    pages_dir.mkdir(parents=True)
    return demo_dir


@pytest.fixture
def import_name(demo_dir):
    views_file = demo_dir / "pages.py"
    views_file.touch()
    import_name = "modules.demo.pages"
    yield import_name
    sys.modules.pop(import_name, None)


def test_is_configured_with_import_name(import_name):
    ui = pkg.UI(import_name)
    assert ui.import_name == import_name


def test_has_generated_name(import_name):
    ui = pkg.UI(import_name)
    assert ui.name == "demo"


def test_has_generated_template_folder(import_name, modules_dir):
    ui = pkg.UI(import_name)
    assert ui.template_folder == str(modules_dir / "demo/templates")


def test_has_generated_static_paths(import_name, modules_dir):
    ui = pkg.UI(import_name)
    assert ui.static_url_path == "../static"
    assert ui.static_folder == str(modules_dir / "demo/static")


def test_has_default_jinja_extensions(import_name):
    ui = pkg.UI(import_name)
    assert ui.jinja_extensions == [".html", ".jinja"]


def test_can_be_configured_by_extensions(import_name):
    ui = pkg.UI(import_name, jinja_extensions=[".j2", ".j3"])
    assert ui.jinja_extensions == [".j2", ".j3"]



@pytest.fixture
def ui_without_url_rules(import_name):
    """ui with mocked add_url_rule"""
    ui = pkg.UI(import_name)
    ui.add_url_rule = MagicMock()
    return ui


@pytest.mark.parametrize("options", [{}, {"methods": ["GET"]}])
def test_route_with_view_function(ui_without_url_rules, options):
    ui = ui_without_url_rules

    @ui.route("/hello", **options)
    def hello():
        pass

    ui.add_url_rule.assert_called_with("/hello", view_func=hello, **options)
    assert ui_without_url_rules.deferred_rules == ["/hello"]


def test_route_with_class_based_view(ui_without_url_rules):
    ui = ui_without_url_rules

    @ui.route("/hello")
    class Hello:
        as_view = MagicMock()

    view_func = Hello.as_view.return_value
    Hello.as_view.assert_called_with("Hello")
    ui.add_url_rule.assert_called_with("/hello", view_func=view_func)
    assert ui_without_url_rules.deferred_rules == ["/hello"]


