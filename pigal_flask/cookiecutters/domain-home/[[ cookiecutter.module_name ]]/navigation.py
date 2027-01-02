from app.extensions import ui


ui.add_link(
    "home",
    label="Accueil",
    to="public_primary_nav",
    url="/",
)

ui.add_link(
    "home",
    label="Accueil",
    to="auth_primary_nav",
    url="/",
)

ui.add_link(
    "dashboard",
    label="Dashboard",
    to="public_primary_nav",
    url="/dashboard",
)

ui.add_link(
    "dashboard",
    label="Dashboard",
    to="dashboard_primary_nav",
    url="/dashboard",
)
