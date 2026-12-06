from app.extensions import nav


nav.add_link(
    "home",
    label="Accueil",
    to="public_primary_nav",
    url="/",
)

nav.add_link(
    "home",
    label="Accueil",
    to="auth_primary_nav",
    url="/",
)

nav.add_link(
    "dashboard",
    label="Dashboard",
    to="public_primary_nav",
    url="/dashboard",
)

nav.add_link(
    "dashboard",
    label="Dashboard",
    to="dashboard_primary_nav",
    url="/dashboard",
)
