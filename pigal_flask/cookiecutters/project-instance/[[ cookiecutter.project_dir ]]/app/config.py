class Config:

    DEBUG = False
    SECRET_KEY = "change-me"
    PIGAL_PROJECT_NAME = "[[ cookiecutter.project_name ]]"
    PIGAL_PROJECT_VERSION = "[[ cookiecutter.project_version ]]"
    PIGAL_DB_URI_TEMPLATE = "sqlite:///{project_dir}/databases/{module_id}.db"
    PIGAL_DB_AUTHENTICATION_CLASS = "pigal_flask.components.db.DBAuthentication"
    PIGAL_DB_AUTHENTICATION_OPTIONS = {"path": "/databases/.dbstore"}
