# Leave Management System

A containerized, enterprise-grade Python & FastAPI microservices backend for an **Employee Leave Management Portal**.

This system handles leave application creation, automatic balance checks, date validations, manager approvals/rejections, and asynchronous notification logging. It utilizes dynamic service discovery via **Consul**, async event messaging via **RabbitMQ**, a centralized **API Gateway**, and implements the **Circuit Breaker** pattern to protect downstream services.

---

## Demo Video

> Click the link below to watch walkthrough and API testing demo:

** https://drive.google.com/file/d/1xKV_xIakCrtC78x77pV6dl0e96oh-nZL/view?usp=sharing **

The demo covers:
- Starting all 6 microservices using Docker Compose
- Consul UI showing dynamic service registration
- RabbitMQ UI showing the exchange and queue
- Login and JWT token generation
- Leave application, approval and rejection flows
- Real-time notification logs printed by the Notification Service

---

## Technical Stack & Architecture

| Component | Technology |
|---|---|
| **Programming Language** | Python 3.10 |
| **Web Framework** | FastAPI |
| **API Gateway** | Custom-built FastAPI Reverse Proxy with Circuit Breaker |
| **Service Discovery** | Consul |
| **Message Broker** | RabbitMQ (via `pika` library) |
| **Authentication** | JWT ( via `PyJWT`) |
| **Data Storage** | In-memory Python dictionaries (MVP) |
| **Containerization** | Docker & Docker Compose |
| **Design Patterns** | Repository Pattern, Interface Segregation, Layered Architecture, Dependency Injection |

---

## API Gateway

This project uses a **custom-built API Gateway** written in **FastAPI (Python)**. Unlike off-the-shelf gateways (Kong, Nginx, AWS API Gateway), this gateway is purpose-built for this system.

### How it works:
1. All client requests enter the system **only** through the API Gateway on port `8000`.
2. The Gateway inspects the URL path prefix to determine the target service:
   - Paths starting with `/api/v1/auth` are routed to `auth-service`.
   - Paths starting with `/api/v1/leaves` are routed to `leave-service`.
3. For protected routes (`/api/v1/leaves`), it **validates the JWT token** from the `Authorization: Bearer <token>` header before forwarding.
4. It **queries Consul** to dynamically resolve the downstream service's IP and port at runtime.
5. It **injects context headers** (`X-User-Id`, `X-User-Role`, `X-Correlation-ID`) into the forwarded request.
6. It **proxies the request** to the resolved downstream URL using `httpx`.

### Key Gateway Files:
| File | Responsibility |
|---|---|
| `api_gateway/app/main.py` | Application entry point |
| `api_gateway/app/router.py` | JWT validation, Consul lookup, and request forwarding logic |
| `api_gateway/app/circuit_breaker.py` | Circuit Breaker state machine (Closed → Open → Half-Open) |
| `api_gateway/app/consul_client.py` | Queries Consul HTTP API to resolve downstream addresses |

---

## Directory Hierarchy

```
Leave Management System/
├── docker-compose.yml                     # Multi-container orchestration config
├── README.md                              # This document
├── Leave_Management_System_Postman.json   # Exported Postman collection JSON
│
├── api_gateway/                           # API Gateway service
│   ├── app/
│   │   ├── main.py                        # Gateway application bootstrapper
│   │   ├── router.py                      # Dynamic routing and JWT validator
│   │   ├── circuit_breaker.py             # Circuit Breaker state machine
│   │   ├── consul_client.py               # Consul catalog lookup
│   │   └── utils/
│   │       ├── constants.py               # Gateway headers & enums
│   │       ├── success_messages.py
│   │       ├── error_messages.py
│   │       └── logger_messages.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── auth_service/                          # User Authentication microservice
│   ├── app/
│   │   ├── main.py                        # Service bootstrapper
│   │   ├── di.py                          # Wires UserRepository & AuthService singletons
│   │   ├── controllers/
│   │   │   └── auth_controller.py         # Exposes API login and registration endpoints
│   │   ├── services/
│   │   │   ├── auth_service.py            # Login logic & triggers balance allocations
│   │   │   └── interfaces/
│   │   │       └── i_auth_service.py      # Abstract AuthService contract
│   │   ├── domain/
│   │   │   ├── models.py                  # User Domain model
│   │   │   ├── repositories/
│   │   │   │   └── user_repository.py     # In-memory User storage & Seeds
│   │   │   └── interfaces/
│   │   │       └── i_user_repository.py   # Abstract UserRepository contract
│   │   ├── dtos/
│   │   │   ├── request/                   # CamelModel request payloads
│   │   │   │   ├── login_request.py
│   │   │   │   └── user_create_request.py
│   │   │   └── response/                  # CamelModel response payloads
│   │   │       ├── login_response.py
│   │   │       └── user_response.py
│   │   ├── auth_handler.py                # Token issuer (PyJWT)
│   │   ├── consul_client.py               # Handles self-registration
│   │   └── utils/
│   │       ├── constants.py
│   │       ├── helper.py                  # Header, email, role validation helpers
│   │       ├── success_messages.py
│   │       ├── error_messages.py
│   │       └── logger_messages.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── leave_service/                         # Leave Balance & Processing microservice
│   ├── app/
│   │   ├── main.py                        # Service bootstrapper
│   │   ├── di.py                          # Wires LeaveRepository & LeaveService singletons
│   │   ├── controllers/
│   │   │   └── leave_controller.py        # Exposes leave apply, approve, and history endpoints
│   │   ├── services/
│   │   │   ├── leave_service.py           # Validates leave balances & overlapping requests
│   │   │   └── interfaces/
│   │   │       └── i_leave_service.py     # Abstract LeaveService contract
│   │   ├── domain/
│   │   │   ├── models.py                  # Balance & Request Domain models
│   │   │   ├── repositories/
│   │   │   │   └── leave_repository.py    # In-memory Leave database & Seeds
│   │   │   └── interfaces/
│   │   │       └── i_leave_repository.py  # Abstract LeaveRepository contract
│   │   ├── dtos/
│   │   │   ├── request/                   # CamelModel request payloads
│   │   │   │   ├── leave_apply_request.py
│   │   │   │   ├── leave_approve_request.py
│   │   │   │   └── leave_init_request.py
│   │   │   └── response/                  # CamelModel response payloads
│   │   │       ├── leave_balance_response.py
│   │   │       └── leave_request_response.py
│   │   ├── rabbitmq_client.py             # Event publisher (pika)
│   │   ├── consul_client.py               # Handles self-registration
│   │   └── utils/
│   │       ├── constants.py
│   │       ├── helper.py                  # Date check & header verification helpers
│   │       ├── success_messages.py
│   │       ├── error_messages.py
│   │       └── logger_messages.py
│   ├── Dockerfile
│   └── requirements.txt
│
└── notification_service/                  # Background event logging service
    ├── app/
    │   ├── main.py                        # Service bootstrapper
    │   ├── rabbitmq_listener.py           # Daemon thread consuming RabbitMQ events
    │   ├── consul_client.py               # Handles self-registration
    │   └── utils/
    │       ├── constants.py
    │       ├── helper.py                  # Payload integrity check helper
    │       ├── success_messages.py
    │       ├── error_messages.py
    │       └── logger_messages.py
    ├── Dockerfile
    └── requirements.txt
```



### Unified Response Format
Every endpoint returns a standard JSON payload:
```json
{
  "status": "success" | "error",
  "httpStatus": 200 | 201 | 400 | 401 | 403 | 404 | 500,
  "message": "message text",
  "data": { ... }
}
```

---

## Dynamic Routing & Resilient Discovery

1. On startup, **Auth**, **Leave**, and **Notification** services register themselves in the **Consul** catalog with their dynamic IP addresses.
2. The **API Gateway** intercepts client traffic. For incoming requests, it checks the path prefix (e.g., `/api/v1/leaves`) and requests the corresponding dynamic URL from Consul.
3. **Resiliency Fallback**: If Consul is unavailable during startup, services fall back to docker-compose network service names (e.g., `http://leave_service:8002`), ensuring zero startup failures.
4. **Circuit Breaker**: The API Gateway wraps external calls. If a downstream service fails three times consecutively, the breaker opens, returning a fast fallback error from `error_messages.py` without overwhelming the service.

---

## Setup & Running with Docker Compose

### Prerequisites
- Docker installed and running (or Docker installed inside WSL on Windows).
- Docker Compose V2 (bundled with Docker Desktop or installed separately).
- Postman installed on your machine for API testing.

### Step 1: Navigate to the Project Root
```bash
# If running on Linux/WSL
cd "/mnt/c/NAGP/Leave Management System"

# If running on native Linux or Mac
cd "/path/to/Leave Management System"
```

### Step 2: Build & Start All Containers
Run the following command in the root folder (where `docker-compose.yml` is located):
```bash
docker compose up --build -d
```
This builds and starts 6 containers:
| Container | Port | Purpose |
|---|---|---|
| `consul` | `8500` | Service discovery registry UI + API |
| `rabbitmq` | `5672`, `15672` | Message broker + Management UI |
| `api_gateway` | `8000` | Single entry point for all client requests |
| `auth_service` | `8001` | JWT authentication + User management |
| `leave_service` | `8002` | Leave balance, application, and approvals |
| `notification_service` | `8003` | Background RabbitMQ consumer + log printer |

### Step 3: Verify All Containers Are Running
```bash
docker compose ps
```
All 6 services should show `Up` status.

### Step 4: Stream Logs (Optional but Recommended)
To watch all service logs in real time as you send requests:
```bash
docker compose logs -f
```
To watch only the notification service for async event prints:
```bash
docker compose logs -f notification_service
```

### Step 5: Stop All Containers
```bash
docker compose down
```

---

## Environment Variables

Each service is fully configurable via environment variables. These are pre-set inside `docker-compose.yml` and do not need to be changed for local development. However, for reference:

### API Gateway
| Variable | Default | Description |
|---|---|---|
| `CONSUL_HOST` | `consul` | Hostname of the Consul service registry container |
| `CONSUL_PORT` | `8500` | Port of the Consul HTTP API |
| `JWT_SECRET` | `super_secret_jwt_key_2026` | Secret key used to verify incoming JWT tokens |
| `JWT_ALGORITHM` | `HS256` | Algorithm used for JWT signature verification |
| `SERVICE_PORT` | `8000` | Port the API Gateway listens on |
| `CB_FAILURE_THRESHOLD` | `3` | Number of failures before circuit breaker opens |
| `CB_RECOVERY_TIMEOUT` | `10` | Seconds before circuit breaker attempts recovery (Half-Open) |

### Auth Service
| Variable | Default | Description |
|---|---|---|
| `CONSUL_HOST` | `consul` | Hostname of the Consul service registry container |
| `CONSUL_PORT` | `8500` | Port of the Consul HTTP API |
| `JWT_SECRET` | `super_secret_jwt_key_2026` | Secret key used to sign JWT tokens |
| `JWT_ALGORITHM` | `HS256` | Algorithm used for JWT signing |
| `SERVICE_PORT` | `8001` | Port the Auth service listens on |
| `SERVICE_HOST` | `auth_service` | Docker container hostname (used for Consul registration) |

### Leave Service
| Variable | Default | Description |
|---|---|---|
| `CONSUL_HOST` | `consul` | Hostname of the Consul service registry container |
| `CONSUL_PORT` | `8500` | Port of the Consul HTTP API |
| `SERVICE_PORT` | `8002` | Port the Leave service listens on |
| `SERVICE_HOST` | `leave_service` | Docker container hostname (used for Consul registration) |
| `RABBITMQ_HOST` | `rabbitmq` | Hostname of the RabbitMQ broker container |
| `RABBITMQ_PORT` | `5672` | AMQP port for RabbitMQ connections |
| `RABBITMQ_USER` | `guest` | RabbitMQ username |
| `RABBITMQ_PASSWORD` | `guest` | RabbitMQ password |

### Notification Service
| Variable | Default | Description |
|---|---|---|
| `CONSUL_HOST` | `consul` | Hostname of the Consul service registry container |
| `CONSUL_PORT` | `8500` | Port of the Consul HTTP API |
| `SERVICE_PORT` | `8003` | Port the Notification service listens on |
| `SERVICE_HOST` | `notification_service` | Docker container hostname (used for Consul registration) |
| `RABBITMQ_HOST` | `rabbitmq` | Hostname of the RabbitMQ broker container |
| `RABBITMQ_PORT` | `5672` | AMQP port for RabbitMQ connections |
| `RABBITMQ_USER` | `guest` | RabbitMQ username |
| `RABBITMQ_PASSWORD` | `guest` | RabbitMQ password |

> **Note**: The `JWT_SECRET` must be identical in both the `api_gateway` and `auth_service` configurations. The Gateway uses it to **verify** tokens, and the Auth Service uses it to **sign** them.

---

## Pre-Defined User Credentials

The following users are automatically seeded in memory when the services start:

| User ID | Email | Password | Role | Manager |
|---|---|---|---|---|
| `emp001` | `employee1@company.com` | `password123` | Employee | `mgr001` |
| `mgr001` | `manager1@company.com` | `password123` | Manager | None |

---

## API Testing Instructions & Scenarios

Use the provided **`Leave_Management_System_Postman.json`** file. Import it directly into Postman.


### Scenarios Configured in the Postman Collection:

1. **Gateway Health Check**:
   - `GET http://localhost:8000/health`
   - Validates the gateway is online.
2. **Login as Pre-defined Employee (`emp001`)**:
   - `POST http://localhost:8000/api/v1/auth/login`
   - Payload: `{"email": "employee1@company.com", "password": "password123"}`
   - Action: Stores the returned JWT in the `employee_token` global variable.
3. **Login as Pre-defined Manager (`mgr001`)**:
   - `POST http://localhost:8000/api/v1/auth/login`
   - Payload: `{"email": "manager1@company.com", "password": "password123"}`
   - Action: Stores the returned JWT in the `manager_token` global variable.
4. **Register a New Employee**:
   - `POST http://localhost:8000/api/v1/auth/register`
   - Payload: `{"email": "new_employee@company.com", "password": "password123", "role": "Employee", "managerId": "mgr001"}`
   - Action: Creates the user and sends a call to Leave Service to initialize Casual (12), Sick (10), and Privilege (15) balances.
5. **View Leave Balances**:
   - `GET http://localhost:8000/api/v1/leaves/balances`
   - Header: `Authorization: Bearer {{employee_token}}`
   - Action: Returns remaining leave balances.
6. **Apply for Casual Leave (Success)**:
   - `POST http://localhost:8000/api/v1/leaves/apply`
   - Header: `Authorization: Bearer {{employee_token}}`
   - Payload:
     ```json
     {
       "leaveType": "Casual Leave",
       "startDate": "2026-06-09",
       "endDate": "2026-06-011",
       "numberOfDays": 3,
       "reason": "Family Event",
       "reportingManager": "mgr001"
     }
     ```
   - Action: Returns the pending leave request. Triggers a `leave.applied` RabbitMQ message which is logged in the `notification_service` container. Saves `leaveId` to globals.
7. **Apply for Leave - Insufficient Balance (Failure)**:
   - `POST http://localhost:8000/api/v1/leaves/apply`
   - Header: `Authorization: Bearer {{employee_token}}`
   - Payload: Apply for 16 days of Casual Leave (exceeds balance of 12).
   - Response: Returns a standard `BAD_REQUEST` error from `error_messages.py`.
8. **Apply for Leave - Overlapping Dates (Failure)**:
   - `POST http://localhost:8000/api/v1/leaves/apply`
   - Header: `Authorization: Bearer {{employee_token}}`
   - Payload: Apply for Sick Leave on `2026-06-02` (overlaps with the applied casual leave dates `2026-06-01` to `2026-06-03`).
   - Response: Returns a standard `BAD_REQUEST` error detailing the overlap.
9. **View Pending Leave Requests (Manager)**:
   - `GET http://localhost:8000/api/v1/leaves/pending`
   - Header: `Authorization: Bearer {{manager_token}}`
   - Action: Returns all pending leave requests for `mgr001`.
10. **Approve Leave Request**:
    - `POST http://localhost:8000/api/v1/leaves/approve/{{applied_leave_id}}`
    - Header: `Authorization: Bearer {{manager_token}}`
    - Payload: `{"status": "Approved", "comments": "Approved..."}`
    - Action: Deducts 3 days from the employee's Casual Leave balance. Logs `[NOTIFICATION]` details inside the `notification_service` log.
11. **View Leave History (Employee)**:
    - `GET http://localhost:8000/api/v1/leaves/history`
    - Header: `Authorization: Bearer {{employee_token}}`
    - Action: Returns history of all leave requests.
