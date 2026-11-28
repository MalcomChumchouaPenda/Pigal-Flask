from flask import Blueprint

# Blueprint du module home
bp = Blueprint(
    "home",
    __name__,
    template_folder="templates"
)

# Enregistrement des pages
from . import pages