stored_emails = []


def add_email(email_data: dict):
    stored_emails.append(email_data)
    return email_data


def get_all_emails():
    return stored_emails


def get_email_by_message_id(message_id: str):
    for email in stored_emails:
        if email["message_id"] == message_id:
            return email
    return None


def update_email_by_message_id(message_id: str, updates: dict):
    for email in stored_emails:
        if email["message_id"] == message_id:
            email.update(updates)
            return email
    return None
