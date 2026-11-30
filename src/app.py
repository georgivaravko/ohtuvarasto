import math
from secrets import token_hex

from flask import Blueprint, Flask, abort, current_app, flash, redirect
from flask import render_template, request, url_for

from varasto import Varasto

web = Blueprint("web", __name__)


def create_app():
    application = Flask(__name__, template_folder="../templates")
    application.secret_key = token_hex(32)
    application.config["WAREHOUSES"] = {}
    application.config["NEXT_WAREHOUSE_ID"] = 1
    application.register_blueprint(web)
    return application


@web.get("/")
def index():
    return render_template(
        "index.html", warehouses=current_app.config["WAREHOUSES"]
    )


@web.post("/warehouses")
def create_warehouse():
    name = request.form.get("name", "").strip()
    capacity = _number(request.form.get("capacity"))
    if not name or capacity is None or capacity < 0:
        return _redirect(
            "Enter a name and a valid non-negative capacity.", "error"
        )

    warehouse_id = current_app.config["NEXT_WAREHOUSE_ID"]
    current_app.config["NEXT_WAREHOUSE_ID"] += 1
    current_app.config["WAREHOUSES"][warehouse_id] = {
        "name": name,
        "stock": Varasto(capacity),
    }
    return _redirect(f"Created warehouse: {name}.")


@web.post("/warehouses/<int:warehouse_id>/<action>")
def update_stock(warehouse_id, action):
    if action not in ("add", "remove"):
        abort(404)
    warehouse = current_app.config["WAREHOUSES"].get(warehouse_id)
    if warehouse is None:
        abort(404)

    amount = _number(request.form.get("amount"))
    if amount is None or amount <= 0:
        return _redirect("Enter a valid amount greater than zero.", "error")

    return _redirect(_change_stock(warehouse, action, amount))


@web.post("/warehouses/<int:warehouse_id>/delete")
def delete_warehouse(warehouse_id):
    warehouses = current_app.config["WAREHOUSES"]
    if warehouse_id not in warehouses:
        abort(404)
    name = warehouses.pop(warehouse_id)["name"]
    return _redirect(f"Deleted warehouse: {name}.")


def _change_stock(warehouse, action, amount):
    stock = warehouse["stock"]
    if action == "add":
        before = stock.saldo
        stock.lisaa_varastoon(amount)
        changed = stock.saldo - before
        return f"Added {changed:g} to {warehouse['name']}."

    changed = stock.ota_varastosta(amount)
    return f"Removed {changed:g} from {warehouse['name']}."


def _redirect(message, category="success"):
    flash(message, category)
    return redirect(url_for("web.index"))


def _number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


app = create_app()


if __name__ == "__main__":
    app.run(debug=False)
