# SOAP client built with Zeep, based on the lesson example
# "Build a Simple SOAP Client in Python that Turns the XML Reply
# into Native Python Objects".
#
# My changes from the example:
# 1. I ask about Ethiopia (ET), my home country, instead of the
#    example's default country.
# 2. The program prints the main result in two forms: the raw XML
#    response and the parsed Python object.
# 3. The returned data is validated before it is used. models.py
#    checks the structure and validation.py checks the values.
#
# The client tries the CountryInfoService first. If that service
# cannot be reached, it says so and uses the Calculator service
# from the same course list instead, so the run still works.

import sys

import requests
from lxml import etree
from zeep import Client
from zeep.exceptions import Fault, TransportError
from zeep.helpers import serialize_object
from zeep.plugins import HistoryPlugin

from models import CountryCodeAndName, CountryInfo, demo_validation
from validation import (BAD_PHONE, CountryDataValidationError,
                        demo_validation as demo_rule_validation,
                        validate_country_info)

COUNTRY_WSDL = ("https://webservice.oorsprong.org/websamples.countryinfo/"
                "CountryInfoService.wso?WSDL")
CALCULATOR_WSDL = "http://www.dneonline.com/calculator.asmx?WSDL"
MY_COUNTRY = "ET"  # my change: Ethiopia instead of the default country


# Read the operation names out of the WSDL
def get_operations(client):
    operations = []
    for service in client.wsdl.services.values():
        for port in service.ports.values():
            operations.extend(port.binding._operations.keys())
    return sorted(set(operations))


# The raw XML of the last response the client received
def raw_xml(history):
    return etree.tostring(
        history.last_received["envelope"], pretty_print=True
    ).decode()


# Call FullCountryInfo and return (raw XML, parsed Python object).
# app.py uses this too, so the Flask service serves the same data.
def fetch_full_country_info(code):
    history = HistoryPlugin()
    client = Client(COUNTRY_WSDL, plugins=[history])
    result = client.service.FullCountryInfo(code)
    return raw_xml(history), serialize_object(result)


def run_country_service(client, history):
    print("Connected. The WSDL lists these operations:")
    for name in get_operations(client):
        print(f"  - {name}")

    print(f"\nCapitalCity('US') -> {client.service.CapitalCity('US')}")
    print(f"CountryName('{MY_COUNTRY}') -> "
          f"{client.service.CountryName(MY_COUNTRY)}")

    # My change: print the result in two forms, the raw XML first
    result = client.service.FullCountryInfo(MY_COUNTRY)
    data = serialize_object(result)
    print("\nForm 1 - the raw XML response from the service:")
    print(raw_xml(history))
    print("Form 2 - the same reply as a parsed Python object:")
    print(f"  {data}")

    # Validate the structure with the Pydantic model
    country = CountryInfo(**data)
    print("\nThe CountryInfo model accepted the response:")
    print(f"  {country.sName} ({country.sISOCode}) - capital "
          f"{country.sCapitalCity}, phone code {country.sPhoneCode}, "
          f"currency {country.sCurrencyISOCode}")
    print(f"  Languages: {[lang.sName for lang in country.Languages]}")

    # Validate the values with my rules. A failed rule raises
    # CountryDataValidationError, handled in main.
    validate_country_info(data)
    print("\nMy validation rules passed: ISO code format, phone "
          "code between 1 and 999, capitalized capital city, "
          "currency code format.")

    # The same rules catching a bad value (phone code 0)
    print("\nChecking a copy of the data with phone code '0':")
    try:
        validate_country_info(BAD_PHONE)
        print("  No error raised (unexpected).")
    except CountryDataValidationError as exc:
        print(f"  Sorry, that country data did not pass validation: "
              f"{exc}")

    # One more operation: the full country list, validated item by item
    country_list = serialize_object(client.service.ListOfCountriesByCode())
    countries = [CountryCodeAndName(**item) for item in country_list]
    print(f"\nListOfCountriesByCode returned {len(countries)} "
          "countries, all validated.")
    print(f"  First three: "
          f"{[(c.sISOCode, c.sName) for c in countries[:3]]}")


def run_calculator_service(client, history):
    print("Connected to the Calculator instead. Its operations:")
    for name in get_operations(client):
        print(f"  - {name}")

    # Print this result in two forms as well, the raw XML first
    result = client.service.Add(15, 7)
    print("\nForm 1 - the raw XML response from the service:")
    print(raw_xml(history))
    print("Form 2 - the same reply as a parsed Python object:")
    print(f"  {result} (a Python {type(result).__name__})")

    print(f"\nSubtract(20, 8) -> {client.service.Subtract(20, 8)}")
    print(f"Multiply(6, 7) -> {client.service.Multiply(6, 7)}")
    print(f"Divide(100, 4) -> {client.service.Divide(100, 4)}")

    # A SOAP fault is caught and printed, not crashed on
    print("\nTrying Divide(1, 0) to see a SOAP fault:")
    try:
        client.service.Divide(1, 0)
        print("  No fault raised (the service did not fault).")
    except Fault as fault:
        print(f"  SOAP Fault handled: {fault.code} - "
              f"{str(fault.message).splitlines()[0]}")

    # The validation step still runs, on the demo data in
    # models.py and validation.py
    print("\nThe country service is down, so here is the validation "
          "step on sample data:")
    print()
    demo_validation()
    print()
    demo_rule_validation()


def main():
    if "--demo-validation" in sys.argv:
        demo_validation()
        print()
        demo_rule_validation()
        return

    print("Connecting to the CountryInfoService...")
    history = HistoryPlugin()
    try:
        client = Client(COUNTRY_WSDL, plugins=[history])
        # A small call first, to check the service itself answers
        client.service.CountryName(MY_COUNTRY)
    except (TransportError, requests.exceptions.RequestException,
            Fault) as exc:
        print(f"The CountryInfoService could not be reached "
              f"({type(exc).__name__}).")
        print("Using the Calculator service from the course list "
              "instead.")
        history = HistoryPlugin()
        client = Client(CALCULATOR_WSDL, plugins=[history])
        run_calculator_service(client, history)
    else:
        try:
            run_country_service(client, history)
        except CountryDataValidationError as exc:
            # The custom exception is handled here, in the main
            # program, with a user friendly message
            print(f"\nSorry, the data that came back did not pass "
                  f"validation: {exc}")
            return

    # A dead endpoint is reported, not crashed on
    print("\nTrying an unreachable WSDL on purpose:")
    try:
        Client("http://127.0.0.1:9/no-such-service?WSDL")
        print("  Unexpectedly connected.")
    except (TransportError, requests.exceptions.RequestException) as exc:
        print(f"  Connection error handled ({type(exc).__name__}). "
              "The program continues.")

    print("\nClient run finished.")


if __name__ == "__main__":
    main()
