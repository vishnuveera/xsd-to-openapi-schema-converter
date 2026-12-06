import io
import logging

from xsdata.codegen.parsers.schema import SchemaParser

logger = logging.getLogger(__name__)


def map_xsd_type_to_json(element_type):
    """Map an XSD primitive type to a JSON Schema type and format.

    The input may be a prefixed QName (xs:int), a Clark-notation
    QName ({namespace}int), or an unqualified local type name.
    """
    if not element_type:
        return "string", None

    type_name = str(element_type).rsplit("}", 1)[-1].rsplit(":", 1)[-1].lower()

    type_mapping = {
        "string": ("string", None),
        "normalizedstring": ("string", None),
        "token": ("string", None),
        "anyuri": ("string", "uri"),
        "boolean": ("boolean", None),
        "byte": ("integer", "int8"),
        "short": ("integer", "int16"),
        "int": ("integer", "int32"),
        "integer": ("integer", None),
        "long": ("integer", "int64"),
        "unsignedbyte": ("integer", "uint8"),
        "unsignedshort": ("integer", "uint16"),
        "unsignedint": ("integer", "uint32"),
        "unsignedlong": ("integer", "uint64"),
        "decimal": ("number", None),
        "float": ("number", "float"),
        "double": ("number", "double"),
    }

    return type_mapping.get(type_name, ("string", None))


def convert_xsd_string_to_openapi(xsd_content):
    """Convert supported XSD complex types into OpenAPI schema components.

    Currently, only named complex types containing xs:sequence elements
    are converted. Other XSD constructs are outside this prototype's scope.
    """
    if not isinstance(xsd_content, str) or not xsd_content.strip():
        raise ValueError("XSD content must be a non-empty string.")

    try:
        logger.info("Starting XSD string conversion.")
        parser = SchemaParser()
        source = io.BytesIO(xsd_content.encode("utf-8"))

        try:
            schema = parser.parse(source)
        except Exception as parse_err:
            logger.error("XSD parsing failed: %s", parse_err)
            raise ValueError("Failed to parse the supplied XSD document.") from parse_err

        schemas = {}
        for complex_type in getattr(schema, "complex_types", []):
            properties = {}
            required = []

            sequence = getattr(complex_type, "sequence", None)
            if sequence:
                for element in sequence.elements:
                    prop_name = element.name
                    if not prop_name:
                        continue

                    json_type, json_format = map_xsd_type_to_json(element.type)
                    property_schema = {"type": json_type}
                    if json_format:
                        property_schema["format"] = json_format
                    properties[prop_name] = property_schema

                    if element.min_occurs is None or element.min_occurs > 0:
                        required.append(prop_name)

            schema_def = {"type": "object", "properties": properties}
            if required:
                schema_def["required"] = required

            if complex_type.name:
                schemas[complex_type.name] = schema_def

        logger.info("XSD conversion completed successfully.")
        return {"components": {"schemas": schemas}}

    except ValueError:
        raise
    except Exception as exc:
        logger.exception("Unexpected error during XSD conversion.")
        raise RuntimeError("XSD conversion failed unexpectedly.") from exc
