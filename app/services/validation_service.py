def validate_extracted_data(extracted_data: dict | None):
    if not extracted_data:
        return {
            "routing_state": "needs_review",
            "validation_result": {
                "is_valid": False,
                "missing_fields": ["extracted_data"],
            },
        }

    required_fields = [
        "vendor_name",
        "invoice_number",
        "invoice_date",
        "customer_name",
        "subtotal",
        "tax_amount",
        "total_amount",
        "currency",
    ]

    missing_fields = [
        field for field in required_fields
        if extracted_data.get(field) in (None, "", [])
    ]

    if missing_fields:
        return {
            "routing_state": "needs_review",
            "validation_result": {
                "is_valid": False,
                "missing_fields": missing_fields,
            },
        }

    if extracted_data["subtotal"] < 0 or extracted_data["tax_amount"] < 0 or extracted_data["total_amount"] < 0:
        return {
            "routing_state": "invalid",
            "validation_result": {
                "is_valid": False,
                "missing_fields": [],
            },
        }

    if extracted_data["total_amount"] > 10000:
        return {
            "routing_state": "suspicious",
            "validation_result": {
                "is_valid": True,
                "missing_fields": [],
            },
        }

    return {
        "routing_state": "valid",
        "validation_result": {
            "is_valid": True,
            "missing_fields": [],
        },
    }
