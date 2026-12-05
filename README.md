# SOAP API Public Fetch

## Project Overview
This project recreates the lesson's SOAP client in Python.
The client calls a public SOAP service, prints the result
as raw XML and as a parsed Python object, validates the
data, and serves it through a small Flask app.

## Features
- Zeep SOAP client that reads its operations from the WSDL
- Results printed as raw XML and as a parsed Python object
- Pydantic models that check the response structure
- My own validation rules with a custom exception
- Flask service with GET and POST endpoints

## Installation
pip install -r requirements.txt

## Run the Client
python soap_client.py

## Run the Validation Demos
python validation.py
python models.py

## Run the Flask Service
python app.py
Then open http://127.0.0.1:5002/ in a browser, or test
with curl:
curl "http://127.0.0.1:5002/soap?code=ET"

## Results
The CountryInfoService could not be reached from my
network, so the client used the Calculator service from
the same list. Add(15, 7) returned 22, shown as raw XML
and as a parsed Python object, and Divide(1, 0) returned
a SOAP fault, which the program caught and printed.
The Flask POST endpoint accepted the valid Ethiopia
record (200) and rejected the invalid one (400) with
the reason.
