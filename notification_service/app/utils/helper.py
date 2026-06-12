def validate_notification_payload(payload: dict) -> bool:
    """
    Validates that the incoming message payload from RabbitMQ contains necessary fields.
    """
    if not payload or "event" not in payload or "data" not in payload:
        return False
    return True
