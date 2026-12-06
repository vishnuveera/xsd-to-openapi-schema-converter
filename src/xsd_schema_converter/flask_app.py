import logging

from flask import Flask, jsonify, request

from .SchemaConverter import convert_xsd_string_to_openapi

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024  # 1 MiB request limit


@app.post("/convertXmltoJson")
def convert_route():
    """Convert an XSD document sent as the raw HTTP request body."""
    xsd_content = request.get_data(as_text=True)

    if not xsd_content or not xsd_content.strip():
        return jsonify({
            "error": "Empty request body. Please provide valid XSD content."
        }), 400

    try:
        result = convert_xsd_string_to_openapi(xsd_content)
    except ValueError as exc:
        return jsonify({"error": "Validation Error", "details": str(exc)}), 400
    except RuntimeError:
        logger.exception("XSD conversion failed.")
        return jsonify({"error": "Processing Error"}), 500

    return jsonify(result)


if __name__ == "__main__":
    # Use the Flask development server only for local development.
    app.run(host="127.0.0.1", port=5000, debug=False)
