from flask_admin.contrib.sqla import ModelView
from app.extensions import ui, db
from .models import Item


ui.add_admin_view(ModelView(Item, db.session))

