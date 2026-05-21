# Signal to Service: Django Architecture Refactoring

This project demonstrates the transition from a Django Signal-based architecture (implicit logic) to a robust Service Layer architecture (explicit logic) for improved testability, performance, and transaction consistency.

## Project Overview

The core objective is to synchronize `UserStats` based on `Order` operations.
1. **Phase 1:** Utilize Django Signals (`post_save`) to attempt to decouple logic magically.
2. **Phase 2:** Expose the hidden flaws of Signals through explicit unit tests, specifically isolating test environments and proving that QuerySet bulk operations bypass signals natively, causing fragmented backend data states.
3. **Phase 3:** Extract the behavior into a `create_order` explicit functional Service pattern (`orders/services.py`) wrapped in `transaction.atomic()`.
4. **Phase 4:** Utilize Django custom management commands to benchmark both approaches (N+1 bottleneck logic vs fast optimized `F()` database operations via the service).

## Features
- **Containerized Implementation:** Handled via `docker-compose.yml` linking a `PostgreSQL` db container securely with auto-migrating Django instances.
- **Service Isolation:** Strict tests proving proper module scopes using `unittest.mock` disconnection logic in `setUp` and `tearDown`.
- **Benchmarking CLI:** A `benchmark_updates` CLI execution command parsing custom logic and estimating time comparisons directly.

---

## Local Setup & Execution

### 1. Configure the Environment
Copy the example environment securely to instantiate variables.
```bash
cp .env.example .env
```

### 2. Run via Docker Compose
This will spin up both the database and the app seamlessly. It includes health checks and handles database schema migrations natively on startup.
```bash
docker-compose up -d --build
```
The Django application will be reachable locally at `http://localhost:8000`.

### 3. Run the Test Suites
Run the exhaustive unit tracking tests (testing services, bulk bypass proof, testing isolations):
```bash
docker-compose exec app python manage.py test orders
```

### 4. Running Benchmarks
Evaluate the exact speed constraints distinguishing native signals versus high-level bulk optimizations via the Service layer:
```bash
docker-compose exec app python manage.py benchmark_updates
```
*Sample Output:*
```text
Signal approach time: 15.0014s
Optimized service time: 0.0431s
Speedup factor: 347.95x
```
