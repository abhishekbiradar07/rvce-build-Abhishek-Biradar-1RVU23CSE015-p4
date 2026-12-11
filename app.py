import csv
import os
from decimal import Decimal, InvalidOperation

from flask import Flask, jsonify, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "p4_pincodes.csv")

app = Flask(__name__)


def _parse_cap(value):
    """Blank or invalid max_cod -> 0 (assumption 3)."""
    try:
        return int(Decimal((value or "").strip()))
    except (InvalidOperation, ValueError):
        return 0


def load_pincodes(path=CSV_PATH):
    """Load CSV into {pincode: {serviceable, cod_allowed, max_cod}}.

    Duplicate pincodes are merged using the stricter rule (assumption 1):
    serviceable and cod_allowed must be Y in every row, max_cod is the minimum.
    """
    data = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            pin = row["pincode"].strip()
            rec = {
                "serviceable": row["serviceable"].strip().upper() == "Y",
                "cod_allowed": row["cod_allowed"].strip().upper() == "Y",
                "max_cod": _parse_cap(row["max_cod"]),
            }
            if pin in data:
                old = data[pin]
                rec = {
                    "serviceable": old["serviceable"] and rec["serviceable"],
                    "cod_allowed": old["cod_allowed"] and rec["cod_allowed"],
                    "max_cod": min(old["max_cod"], rec["max_cod"]),
                }
            data[pin] = rec
    return data


PINCODES = load_pincodes()


def _error(message):
    return jsonify({"error": message}), 400


@app.get("/")
def index():
    return jsonify(
        message="Pincode serviceability API",
        usage="/serviceability?pincode=560020&cod_amount=1200",
    )


@app.get("/favicon.ico")
def favicon():
    return "", 204


@app.get("/serviceability")
def serviceability():
    pincode = (request.args.get("pincode") or "").strip()
    if not (len(pincode) == 6 and pincode.isascii() and pincode.isdigit()):
        return _error("pincode must be exactly 6 digits")

    raw_amount = (request.args.get("cod_amount") or "").strip()
    if raw_amount == "":
        amount = Decimal(0)
    else:
        try:
            amount = Decimal(raw_amount)
        except InvalidOperation:
            return _error("cod_amount must be a number")
        if not amount.is_finite():
            return _error("cod_amount must be a number")
        if amount < 0:
            return _error("cod_amount must not be negative")

    rec = PINCODES.get(pincode)
    if rec is None:
        return jsonify(pincode=pincode, serviceable=False, cod_allowed=False,
                       reason="Pincode not found in serviceable list")

    if not rec["serviceable"]:
        # Assumption 2: unserviceable means COD is never allowed.
        return jsonify(pincode=pincode, serviceable=False, cod_allowed=False,
                       reason="Pincode is not serviceable")

    reason = None
    cod_ok = True
    if amount > 0:
        if not rec["cod_allowed"]:
            # Assumption 4: cod_allowed=N overrides max_cod.
            cod_ok, reason = False, "COD is not available for this pincode"
        elif amount > rec["max_cod"]:
            # Assumption 3 covers blank cap (stored as 0).
            cod_ok = False
            reason = f"COD amount exceeds the maximum of {rec['max_cod']} for this pincode"

    return jsonify(pincode=pincode, serviceable=True, cod_allowed=cod_ok, reason=reason)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
