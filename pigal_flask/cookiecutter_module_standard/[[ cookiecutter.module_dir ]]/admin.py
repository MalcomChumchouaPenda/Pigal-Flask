from flask_admin.contrib.sqla import ModelView
from app.extensions import admin, db
from .models import Item


admin.add_view(ModelView(Item, db.session))

