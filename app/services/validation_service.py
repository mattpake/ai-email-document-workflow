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

    confidence_score = extracted_data.get("confidence_score")
    review_recommendation = extracted_data.get("review_recommendation")

    if confidence_score is not None and confidence_score < 0.85:
        return {
            "routing_state": "needs_review",
            "validation_result": {
                "is_valid": True,
                "missing_fields": [],
            },
        }

    if review_recommendation == "review":
        return {
            "routing_state": "needs_review",
            "validation_result": {
                "is_valid": True,
                "missing_fields": [],
            },
        }

    if review_recommendation == "reject":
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
