import time
from typing import Dict
from api_gateway.app.config import Config
from api_gateway.app.utils.constants import HttpStatus
from api_gateway.app.utils.error_messages import CIRCUIT_OPEN

class CircuitBreakerState:
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"

class CircuitBreaker:
    def __init__(self, service_name: str):
        self.service_name = service_name
        self.state = CircuitBreakerState.CLOSED
        self.failure_count = 0
        self.last_failure_time = 0.0

    def allow_request(self) -> bool:
        if self.state == CircuitBreakerState.OPEN:
            if time.time() - self.last_failure_time > Config.RECOVERY_TIMEOUT:
                self.state = CircuitBreakerState.HALF_OPEN
                return True
            return False
        return True

    def record_success(self):
        self.failure_count = 0
        self.state = CircuitBreakerState.CLOSED

    def record_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()
        if self.failure_count >= Config.FAILURE_THRESHOLD:
            self.state = CircuitBreakerState.OPEN

# Registry mapping service name to breaker
_breakers: Dict[str, CircuitBreaker] = {}

def get_breaker(service_name: str) -> CircuitBreaker:
    if service_name not in _breakers:
        _breakers[service_name] = CircuitBreaker(service_name)
    return _breakers[service_name]
