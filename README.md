# XSD-to-OpenAPI Schema Converter

A Python prototype that parses XML Schema Definition (XSD) documents and converts supported named complex types into OpenAPI-compatible schema components.

> **Scope:** This project currently converts named complex types containing xs:sequence elements. It is not a complete XSD-to-OpenAPI implementation.

## How it works

1. Accept an XSD document as the raw body of an HTTP POST request.
2. Parse the document with xsdata.
3. Convert supported primitive XSD types into JSON Schema property types.
4. Preserve required versus optional sequence elements using minOccurs.
5. Return the result under components.schemas.

## Technology

- Python
- Flask
- xsdata
- XML Schema Definition (XSD)
- OpenAPI / JSON Schema

## Repository layout

\`\`\`text
.
├── docs/
│   └── architecture.md
├── examples/
│   ├── basic.xsd
│   └── expected_schema.json
├── src/
│   └── xsd_schema_converter/
│       ├── __init__.py
│       ├── SchemaConverter.py
│       └── flask_app.py
├── tests/
│   └── test_converter.py
└── requirements.txt
\`\`\`

## Local setup (Windows PowerShell)

Use Python 3.10 or newer.

\`\`\`powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install pytest
$env:PYTHONPATH = "src"
python -m xsd_schema_converter.flask_app
\`\`\`

The API listens on http://127.0.0.1:5000.

## API usage

Endpoint: POST /convertXmltoJson

Send the XSD XML directly as the request body:

\`\`\`powershell
$xsd = Get-Content -Raw .\\examples\\basic.xsd
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/convertXmltoJson -ContentType "application/xml" -Body $xsd
\`\`\`

The response contains an OpenAPI-style components object. The included example's Balance property is represented as a JSON Schema number without forcing a floating-point format.

## Run tests

From the repository root:

\`\`\`powershell
$env:PYTHONPATH = "src"
python -m pytest -q
\`\`\`

## Supported primitive mappings

| XSD type | JSON Schema type | Format |
|---|---|---|
| string | string | — |
| boolean | boolean | — |
| byte / short / int / long | integer | int8 / int16 / int32 / int64 |
| unsigned integer types | integer | uint8 / uint16 / uint32 / uint64 |
| decimal | number | — |
| float | number | float |
| double | number | double |

Unrecognized or custom types currently fall back to string. The converter does not yet resolve references to named simple types or complex types.

## Current limitations

- Only named complex types with xs:sequence are converted.
- xs:choice, xs:all, attributes, inheritance, restrictions, enumerations, nested complex types, and external schema imports are not implemented.
- Numeric range constraints and occurrence limits beyond required/optional are not represented.
- The response is an OpenAPI components fragment, not a complete OpenAPI document.

## Security

The API limits request bodies to 1 MiB. Do not submit confidential schemas, credentials, or customer data to a publicly deployed instance. The included example is synthetic.

## Project status

Prototype. Run the tests and validate the supported schema subset before using the output in an integration workflow.
