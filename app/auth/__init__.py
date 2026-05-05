from flask import Blueprint

auth = Blueprint(
    "auth",
    __name__,
    url_prefix=""  # keeps routes like /login instead of /auth/login
)

from . import routes