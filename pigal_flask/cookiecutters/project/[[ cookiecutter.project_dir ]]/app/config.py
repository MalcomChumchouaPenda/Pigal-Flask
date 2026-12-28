class Config:

    DEBUG = False
    SECRET_KEY = "change-me"
    PIGAL_PROJECT_NAME = "[[ cookiecutter.project_name ]]"
    PIGAL_PROJECT_VERSION = "[[ cookiecutter.project_version ]]"
    PIGAL_DB_URI_TEMPLATE = "sqlite:///{project_dir}/databases/{module_id}.db"
    PIGAL_DB_SECURITY_PATH = "{project_dir}/databases/.dbstore"
    PIGAL_DB_SECURITY_KEY = "my-secret"
    PIGAL_DB_ROOT_PASSWORD = "admin"
