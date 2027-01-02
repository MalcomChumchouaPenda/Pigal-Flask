from app.extensions import db
from .models import Item


class ItemView(db.ModelView):
    model = Item
