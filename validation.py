# Validation rules for the data the SOAP service returns.
# Four columns of the FullCountryInfo response are checked:
#   sISOCode          - exactly two uppercase letters (ET, US)
#   sPhoneCode        - a number from 1 to 999
#   sCapitalCity      - starts with a capital letter
#   sCurrencyISOCode  - exactly three uppercase letters (ETB)
# When a check fails, a custom exception is raised with the invalid
# value and the condition it was expected to meet. The main program
# handles it and prints a user friendly message.
# Run this file on its own (python validation.py) for a demo with
# one valid and two invalid records.

import re


class CountryDataValidationError(Exception):
    # Raised when a country record fails one of the rules below.
    # The message names the invalid value and the expected condition.
    pass


def validate_country_info(data: dict) -> None:
    # Check one record against the rules. Raises
    # CountryDataValidationError on the first rule that fails.
    iso_code = data.get("sISOCode", "")
    if not re.fullmatch(r"[A-Z]{2}", str(iso_code)):
        raise CountryDataValidationError(
            f"sISOCode value '{iso_code}' is invalid: expected exactly "
            "two uppercase letters, for example 'ET'."
        )

    phone_code = str(data.get("sPhoneCode", ""))
    if not phone_code.isdigit() or not (1 <= int(phone_code) <= 999):
        raise CountryDataValidationError(
            f"sPhoneCode value '{phone_code}' is invalid: expected a "
            "number between 1 and 999."
        )

    capital = str(data.get("sCapitalCity", ""))
    if not capital or not capital[0].isupper():
        raise CountryDataValidationError(
            f"sCapitalCity value '{capital}' is invalid: expected a "
            "capitalized city name, for example 'Addis Ababa'."
        )

    currency = str(data.get("sCurrencyISOCode", ""))
    if not re.fullmatch(r"[A-Z]{3}", currency):
        raise CountryDataValidationError(
            f"sCurrencyISOCode value '{currency}' is invalid: expected "
            "exactly three uppercase letters, for example 'ETB'."
        )


# Sample payloads in the exact shape FullCountryInfo returns.
VALID_ET = {
    "sISOCode": "ET",
    "sName": "Ethiopia",
    "sCapitalCity": "Addis Ababa",
    "sPhoneCode": "251",
    "sContinentCode": "AF",
    "sCurrencyISOCode": "ETB",
    "sCountryFlag": "https://www.oorsprong.org/WebSamples.CountryInfo/Flags/Ethiopia.jpg",
    "Languages": [{"sISOCode": "amh", "sName": "Amharic"}],
}

BAD_PHONE = dict(VALID_ET, sPhoneCode="0")
BAD_CAPITAL = dict(VALID_ET, sCapitalCity="addis ababa")


def demo_validation() -> None:
    print("=" * 70)
    print("VALIDATION DEMO - custom exception and friendly error messages")
    print("=" * 70)

    print("\n[1] Valid record (Ethiopia, phone code 251):")
    try:
        validate_country_info(VALID_ET)
        print("    Passed all checks: ISO code, phone code range, "
              "capitalized capital, currency code.")
    except CountryDataValidationError as exc:
        print(f"    Unexpected failure: {exc}")

    print("\n[2] Invalid record (phone code '0'):")
    try:
        validate_country_info(BAD_PHONE)
        print("    ERROR: invalid data was accepted (should not happen)")
    except CountryDataValidationError as exc:
        print(f"    Sorry, that country data did not pass validation: {exc}")

    print("\n[3] Invalid record (capital city not capitalized):")
    try:
        validate_country_info(BAD_CAPITAL)
        print("    ERROR: invalid data was accepted (should not happen)")
    except CountryDataValidationError as exc:
        print(f"    Sorry, that country data did not pass validation: {exc}")

    print("\nValidation demo finished: valid data passed, invalid data "
          "was stopped with a clear message.")


if __name__ == "__main__":
    demo_validation()
