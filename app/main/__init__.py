from flask import Blueprint

main = Blueprint(
    "main",
    __name__,
    url_prefix=""  # keeps routes like "/" instead of "/main/"
)

from . import routes