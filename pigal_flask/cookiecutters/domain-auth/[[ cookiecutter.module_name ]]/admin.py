from wtforms import PasswordField
from werkzeug.security import generate_password_hash
from app.extensions import db
from .models import User, Role, Permission


class UserView(db.ModelView):
    model = User
    column_list = ["name", "roles", "permissions"]
    column_searchable_list = ["name"]
    column_exclude_list = ["password"]
    form_columns = ["name", "password", "roles", "permissions"]
    form_extra_fields = {"password": PasswordField("Password")}

    def on_model_change(self, form, model, is_created):
        if form.password.data:
            model.password = generate_password_hash(form.password.data)
        elif is_created:
            raise ValueError("Password is required")


class RoleView(db.ModelView):
    model = Role
    column_list = ["name", "users"]
    column_searchable_list = ["name"]
    form_columns = ["name", "users"]


class PermissionView(db.ModelView):
    model = Permission
    column_list = ["name", "users"]
    column_searchable_list = ["name"]
    form_columns = ["name", "users"]
