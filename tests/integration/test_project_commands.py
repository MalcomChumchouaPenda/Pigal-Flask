import pytest
from click.testing import CliRunner
from pigal_flask.__main__ import cli


CONFIG_CODE = """
    \nclass Config:
    \n    PIGAL_DB_AUTHENTICATION_CLASS = "app.security.DBAuth"
"""

SECURITY_CODE = """
    \nclass DBAuth:
    \n    def create_default_user(self, name, pwd):
    \n        return name, pwd, "success"
"""


@pytest.fixture
def project_dir(tmp_path, monkeypatch):
    # Given
    project_dir = tmp_path / "fakeproject"
    (project_dir / "app").mkdir(parents=True)
    (project_dir / "app/config.py").write_text(CONFIG_CODE)
    (project_dir / "app/security.py").write_text(SECURITY_CODE)
    (project_dir / "domains/home").mkdir(parents=True)
    (project_dir / "domains/auth").mkdir(parents=True)
    (project_dir / "themes").mkdir()
    monkeypatch.chdir(project_dir)
    return project_dir


@pytest.mark.usefixtures("project_dir")
def test_create_dbuser_with_minimal_args():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["create-dbuser", "demo", "demo"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert result.output == ""
