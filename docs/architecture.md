# Architecture

## Scope

The service converts a deliberately limited subset of XSD into an OpenAPI-style
components fragment. It is a prototype, not a complete XSD implementation.

## Request flow

\`\`\`mermaid
flowchart TD
    A[HTTP client] --> B[Flask route]
    B --> C[Empty-body validation and 1 MiB limit]
    C --> D[SchemaParser from xsdata]
    D --> E[Named complex types]
    E --> F[xs:sequence element mapping]
    F --> G[components.schemas JSON response]
\`\`\`

## Components

- \`src/xsd_schema_converter/flask_app.py\`: Flask endpoint, request-size limit,
  request validation, and HTTP error responses.
- \`src/xsd_schema_converter/SchemaConverter.py\`: XSD parsing, primitive type
  mapping, and required-property detection.
- \`examples/basic.xsd\`: synthetic input schema.
- \`examples/expected_schema.json\`: expected output for the sample.
- \`tests/test_converter.py\`: primitive type, sample conversion, optional-field,
  empty-input, and malformed-XML tests.

## API contract

- Method: \`POST\`
- Path: \`/convertXmltoJson\`
- Content: raw XML request body
- Success: JSON object containing \`components.schemas\`
- Empty or malformed input: HTTP 400
- Unexpected conversion failure: HTTP 500 with a generic response

## Supported subset

The converter currently handles named complex types containing \`xs:sequence\`.
It maps common XSD primitive types to JSON Schema types and uses \`minOccurs\`
to decide whether a property belongs in the \`required\` array.

## Known limitations

The implementation does not yet support \`xs:choice\`, \`xs:all\`, attributes,
inheritance, restrictions, enumerations, nested complex types, named type
reference resolution, external schema imports, or numeric range constraints.
It returns an OpenAPI components fragment rather than a complete OpenAPI
document.

## Local execution

From the repository root, set \`PYTHONPATH=src\` and run:

\`\`\`powershell
python -m xsd_schema_converter.flask_app
\`\`\`

The development server binds to \`127.0.0.1:5000\`. Do not use Flask's built-in
development server as a production deployment server.
