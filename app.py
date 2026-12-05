# Flask service for the SOAP client.
# It serves the client's result over HTTP, so a browser or an API
# client can use the country data without speaking SOAP itself.
#
#   GET  /                 a short guide to the endpoints
#   GET  /soap?code=ET     live country lookup. Returns the parsed
#                          data as JSON, the raw XML, and the
#                          validation result.
#   POST /soap/validate    send a country record as JSON and get it
#                          checked by the same validation rules.
#                          200 when valid, 400 with the reason when not.
#
# Run: python app.py   (listens on http://127.0.0.1:5002)
# Port 5002 because port 5000 was already being used on my
# machine by another app, the same problem I had in Module 4.

from flask import Flask, jsonify, request
from requests.exceptions import RequestException
from zeep.exceptions import Fault, TransportError

from soap_client import fetch_full_country_info
from validation import CountryDataValidationError, validate_country_info

app = Flask(__name__)


# Endpoint guide
@app.route("/", methods=["GET"])
def index():
    return (
        "SOAP client service is running.\n\n"
        "GET  /soap?code=ET    live country lookup through the SOAP "
        "client (JSON: parsed data, raw XML, validation result)\n"
        "POST /soap/validate   POST a country record as JSON to have "
        "it validated (200 = valid, 400 = invalid with the reason)\n"
    ), 200, {"Content-Type": "text/plain"}


# Live country lookup through the SOAP client
@app.route("/soap", methods=["GET"])
def soap_result():
    code = (request.args.get("code") or "ET").strip().upper()
    try:
        raw_xml, parsed = fetch_full_country_info(code)
    except (TransportError, RequestException, Fault) as exc:
        return jsonify(
            error=f"Sorry, the SOAP service could not be reached or "
                  f"answered with a fault: {exc}"
        ), 502

    try:
        validate_country_info(parsed)
        validation = "passed"
    except CountryDataValidationError as exc:
        return jsonify(
            country_code=code,
            data=parsed,
            raw_xml=raw_xml,
            validation="failed",
            error=f"Sorry, that country data did not pass "
                  f"validation: {exc}",
        ), 422

    return jsonify(
        country_code=code,
        data=parsed,
        raw_xml=raw_xml,
        validation=validation,
    )


# Validate a country record sent as JSON
@app.route("/soap/validate", methods=["POST"])
def soap_validate():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify(
            valid=False,
            error="Please send a JSON object with the country fields, "
                  "for example sISOCode, sCapitalCity, sPhoneCode and "
                  "sCurrencyISOCode.",
        ), 400
    try:
        validate_country_info(data)
    except CountryDataValidationError as exc:
        return jsonify(
            valid=False,
            error=f"Sorry, that country data did not pass "
                  f"validation: {exc}",
        ), 400
    return jsonify(
        valid=True,
        message="The country record passed all validation checks.",
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5002)
