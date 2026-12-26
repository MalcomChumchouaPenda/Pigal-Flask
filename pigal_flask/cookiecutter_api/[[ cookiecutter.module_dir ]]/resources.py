from flask_restx import Resource, fields
from app.extensions import api, db
from .models import Item


ns = api.Namespace("[[ cookiecutter.module_dir ]]")


item_model = ns.model(
    "[[ cookiecutter.module_dir ]].Item",
    {
        "id": fields.Integer(readonly=True),
        "title": fields.String(required=True, max_length=120),
    },
)


@ns.route("/items")
class ItemList(Resource):

    @ns.marshal_list_with(item_model)
    def get(self):
        """List all items."""
        return Item.query.order_by(Item.id.desc()).all()

    @ns.expect(item_model, validate=True)
    @ns.marshal_with(item_model, code=201)
    def post(self):
        """Create an item."""
        data = ns.payload
        item = Item(title=data["title"])
        db.session.add(item)
        db.session.commit()
        return item, 201


@ns.route("/items/<int:item_id>")
@ns.param("item_id", "The item identifier")
class ItemResource(Resource):

    @ns.marshal_with(item_model)
    def get(self, item_id):
        """Get an item."""
        return db.get_or_404(Item, item_id)

    @ns.expect(item_model, validate=True)
    @ns.marshal_with(item_model)
    def put(self, item_id):
        """Update an item."""
        item = db.get_or_404(Item, item_id)
        data = ns.payload
        item.title = data["title"]
        db.session.commit()
        return item

    def delete(self, item_id):
        """Delete an item."""
        item = db.get_or_404(Item, item_id)
        db.session.delete(item)
        db.session.commit()
        return "", 204
