from app.extensions import api


@api.unauthenticated_handler
def on_unauthenticated():
    return {"message": "unauthenticated"}, 401


@api.access_denied_handler
def on_access_denied():
    return {"message": "access denied"}, 403
