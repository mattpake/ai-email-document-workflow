def validate_extracted_data(extracted_data: dict | None) -> dict:
    if not extracted_data:
        return {
            "routing_state": "needs_review",
            "validation_result": {
                "is_valid": False,
                "missing_fields": ["extracted_data"],
            },
        }

    required_fields = ["vendor_name", "invoice_number", "total_amount", "currency"]
    missing_fields = [field for field in required_fields if not extracted_data.get(field)]

    if missing_fields:
        return {
            "routing_state": "needs_review",
            "validation_result": {
                "is_valid": False,
                "missing_fields": missing_fields,
            },
        }

    return {
        "routing_state": "valid",
        "validation_result": {
            "is_valid": True,
            "missing_fields": [],
        },
    }
