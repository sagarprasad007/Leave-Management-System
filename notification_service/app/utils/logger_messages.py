SERVICE_REGISTERED = "Notification service registered in Consul: {address}:{port}."
SERVICE_DEREGISTERED = "Notification service deregistered from Consul."
LISTENING = "Listening for leave notifications on queue: {queue}."
RECEIVED_EVENT = "Event received from RabbitMQ: {event_type}."

# Specific formatted notifications (printed to console/logs as requested by assignment)
NOTIFICATION_APPLIED = "[NOTIFICATION] Employee {user_id} has applied for {leave_type} ({days} days) from {start_date} to {end_date}. Reason: {reason}. Status: {status}. Reporting Manager: {manager_id}."
NOTIFICATION_APPROVED = "[NOTIFICATION] Leave request {leave_id} for Employee {user_id} has been APPROVED by Manager {manager_id}."
NOTIFICATION_REJECTED = "[NOTIFICATION] Leave request {leave_id} for Employee {user_id} has been REJECTED by Manager {manager_id}. Comments: {comments}."
ERROR_LOG = "Notification service exception: {error_details}."
