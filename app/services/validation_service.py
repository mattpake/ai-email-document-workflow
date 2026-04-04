def validate_extracted_data(extracted_data: dict | None) -> dict:
    if not extracted_data:
        return {
            "routing_state": "needs_review",
            "validation_result": {
                "is_valid": False,
                "missing_fields": ["extracted_data"],
            },
        }

    total_amount = extracted_data.get("total_amount")
    currency = extracted_data.get("currency")
    invoice_number = extracted_data.get("invoice_number")
    vendor_name = extracted_data.get("vendor_name")

    # invalid rules first
    if total_amount is not None and total_amount <= 0:
        return {
            "routing_state": "invalid",
            "validation_result": {
                "is_valid": False,
                "missing_fields": [],
            },
        }

    if currency is not None and str(currency).strip() == "":
        return {
            "routing_state": "invalid",
            "validation_result": {
                "is_valid": False,
                "missing_fields": [],
            },
        }

    # suspicious rules second
    if total_amount is not None and total_amount > 10000:
        return {
            "routing_state": "suspicious",
            "validation_result": {
                "is_valid": True,
                "missing_fields": [],
            },
        }

    if (vendor_name is None or str(vendor_name).strip() == "") and total_amount:
        return {
            "routing_state": "suspicious",
            "validation_result": {
                "is_valid": False,
                "missing_fields": ["vendor_name"],
            },
        }

    # missing fields -> needs_review
    required_fields = ["vendor_name", "invoice_number", "total_amount", "currency"]
    missing_fields = []

    for field in required_fields:
        value = extracted_data.get(field)
        if value is None:
            missing_fields.append(field)
        elif isinstance(value, str) and value.strip() == "":
            missing_fields.append(field)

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
