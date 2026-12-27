from app.extensions import db
from .models import Item


db.add_view(db.ModelView(Item, db.session))
