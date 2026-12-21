from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.extensions import db, rbac
from .models import Item


bp = Blueprint("[[ cookiecutter.module_dir ]]", __name__)


@bp.get("/")
def index():
    return render_template("[[ cookiecutter.module_dir ]]/index.jinja")


@bp.get("/items")
@rbac.login_required
def get_items():
    items = Item.query.order_by(Item.id.desc()).all()
    return render_template("[[ cookiecutter.module_dir ]]/items/index.jinja", items=items)


@bp.get("/items/<int:item_id>")
@rbac.login_required
def get_item(item_id):
    item = db.get_or_404(Item, item_id)
    return render_template("[[ cookiecutter.module_dir ]]/items/detail.jinja", item=item)


@bp.route("/items/create", methods=["GET", "POST"])
@rbac.login_required
def create_item():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        if not title:
            flash("Title is required.", "danger")
            return render_template("[[ cookiecutter.module_dir ]]/items/create.jinja")

        item = Item(title=title)
        db.session.add(item)
        db.session.commit()
        flash("Item created successfully.", "success")
        return redirect(url_for("[[ cookiecutter.module_dir ]].get_items"))

    return render_template("[[ cookiecutter.module_dir ]]/items/create.jinja")


@bp.route("/items/<int:item_id>/edit", methods=["GET", "POST"])
@rbac.login_required
def edit_item(item_id):
    item = db.get_or_404(Item, item_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()

        if not title:
            flash("Title is required.", "danger")
            return render_template("[[ cookiecutter.module_dir ]]/items/edit.jinja", item=item)

        item.title = title
        db.session.commit()

        flash("Item updated successfully.", "success")
        return redirect(url_for("[[ cookiecutter.module_dir ]].get_items"))

    return render_template("[[ cookiecutter.module_dir ]]/items/edit.jinja", item=item)


@bp.post("/items/<int:item_id>/delete")
@rbac.login_required
def delete_item(item_id):
    item = db.get_or_404(Item, item_id)

    db.session.delete(item)
    db.session.commit()

    flash("Item deleted successfully.", "success")
    return redirect(url_for("[[ cookiecutter.module_dir ]].get_items"))
