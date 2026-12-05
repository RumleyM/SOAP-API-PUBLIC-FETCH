# Pydantic models for the CountryInfoService responses.
# The models match the types in the service's WSDL. soap_client.py
# uses them to check live responses, and running this file on its own
# (python models.py) demos one valid response being accepted and two
# invalid ones being rejected.

from typing import List

from pydantic import BaseModel, ValidationError


class Currency(BaseModel):
    # Matches tCurrency in the WSDL

    sISOCode: str
    sName: str


class Language(BaseModel):
    # Matches tLanguage in the WSDL

    sISOCode: str
    sName: str


class CountryInfo(BaseModel):
    # Matches tCountryInfo, returned by FullCountryInfo

    sISOCode: str
    sName: str
    sCapitalCity: str
    sPhoneCode: str
    sContinentCode: str
    sCurrencyISOCode: str
    sCountryFlag: str
    Languages: List[Language]


class CountryCodeAndName(BaseModel):
    # Matches tCountryCodeAndName, the items in the country list

    sISOCode: str
    sName: str


# A full country info payload in the exact shape FullCountryInfo returns
# for Ethiopia (values as the service reports them).
ETHIOPIA_FULL_INFO = {
    "sISOCode": "ET",
    "sName": "Ethiopia",
    "sCapitalCity": "Addis Ababa",
    "sPhoneCode": "251",
    "sContinentCode": "AF",
    "sCurrencyISOCode": "ETB",
    "sCountryFlag": "https://www.oorsprong.org/WebSamples.CountryInfo/Flags/Ethiopia.jpg",
    "Languages": [
        {"sISOCode": "amh", "sName": "Amharic"},
        {"sISOCode": "orm", "sName": "Oromo"},
        {"sISOCode": "tir", "sName": "Tigrinya"},
    ],
}

COUNTRY_LIST_SAMPLE = [
    {"sISOCode": "ET", "sName": "Ethiopia"},
    {"sISOCode": "US", "sName": "United States"},
    {"sISOCode": "KE", "sName": "Kenya"},
]


def demo_validation() -> None:
    print("=" * 70)
    print("PART 2 DEMO - Pydantic validation of SOAP response structures")
    print("=" * 70)

    # --- Valid case 1: a complex full country info response ---------------
    print("\n[1] VALID complex response (FullCountryInfo for Ethiopia):")
    country = CountryInfo(**ETHIOPIA_FULL_INFO)
    print("    Accepted by CountryInfo model:")
    print(f"    {country.sName} ({country.sISOCode}) - capital "
          f"{country.sCapitalCity}, phone code {country.sPhoneCode}, "
          f"currency {country.sCurrencyISOCode}")
    print(f"    Languages validated: "
          f"{[lang.sName for lang in country.Languages]}")

    # --- Valid case 2: a country list --------------------------------------
    print("\n[2] VALID country list (ListOfCountries response items):")
    countries = [CountryCodeAndName(**item) for item in COUNTRY_LIST_SAMPLE]
    for item in countries:
        print(f"    Accepted: {item.sISOCode} - {item.sName}")

    # --- Invalid case 1: wrong type ----------------------------------------
    print("\n[3] INVALID response (Languages given as text, not a list):")
    bad_type = dict(ETHIOPIA_FULL_INFO)
    bad_type["Languages"] = "Amharic"
    try:
        CountryInfo(**bad_type)
        print("    ERROR: invalid data was accepted (should not happen)")
    except ValidationError as exc:
        print("    Rejected. ValidationError handled, details:")
        for err in exc.errors():
            print(f"    - field {err['loc']}: {err['msg']} "
                  f"(type: {err['type']})")

    # --- Invalid case 2: missing required field -----------------------------
    print("\n[4] INVALID response (required field sCapitalCity missing):")
    missing_field = dict(ETHIOPIA_FULL_INFO)
    del missing_field["sCapitalCity"]
    try:
        CountryInfo(**missing_field)
        print("    ERROR: invalid data was accepted (should not happen)")
    except ValidationError as exc:
        print("    Rejected. ValidationError handled, details:")
        for err in exc.errors():
            print(f"    - field {err['loc']}: {err['msg']} "
                  f"(type: {err['type']})")

    print("\nValidation demo finished: valid data accepted, "
          "invalid data rejected safely.")


if __name__ == "__main__":
    demo_validation()
