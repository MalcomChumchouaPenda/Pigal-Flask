from app.extensions import db


user_roles = db.Table(
    "user_roles",
    db.metadatas["auth"],
    db.Column("user_id", db.String(80), db.ForeignKey("users.name"), primary_key=True),
    db.Column("role_id", db.String(80), db.ForeignKey("roles.name"), primary_key=True),
)


user_permissions = db.Table(
    "user_permissions",
    db.metadatas["auth"],
    db.Column("user_id", db.String(80), db.ForeignKey("users.name"), primary_key=True),
    db.Column(
        "permission_id",
        db.String(120),
        db.ForeignKey("permissions.name"),
        primary_key=True,
    ),
)


class User(db.Model):

    __bind_key__ = "auth"
    __tablename__ = "users"

    name = db.Column(db.String(80), primary_key=True)
    password = db.Column(db.String(255), nullable=False)
    roles = db.relationship("Role", secondary=user_roles, back_populates="users")
    permissions = db.relationship(
        "Permission",
        secondary=user_permissions,
        back_populates="users",
    )


class Role(db.Model):

    __bind_key__ = "auth"
    __tablename__ = "roles"

    name = db.Column(db.String(80), primary_key=True)
    users = db.relationship("User", secondary=user_roles, back_populates="roles")


class Permission(db.Model):

    __bind_key__ = "auth"
    __tablename__ = "permissions"

    name = db.Column(db.String(120), primary_key=True)
    users = db.relationship(
        "User",
        secondary=user_permissions,
        back_populates="permissions",
    )
