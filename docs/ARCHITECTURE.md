# Architecture & technical decisions

## Target architecture

- **Clients:** Next.js web/PWA; Expo React Native Android/iOS. Clients contain presentation and input validation only.
- **API:** FastAPI modular application with versioned `/api/v1` routes in production. MVP exposes `/api` routes.
- **Domain modules:** identity/households, ledger, assets-liabilities, goals, analytics, simulation, strategy, history, notifications.
- **Data:** PostgreSQL primary store; object storage for uploaded statements/reports; Redis for cache/queue.
- **Workers:** Celery/RQ for imports, scheduled reports, forecasting and Monte Carlo jobs.
- **AI gateway:** provider-agnostic LLM adapter; tool registry with allowlisted functions; retrieval from approved financial education content.
- **ML platform:** scikit-learn/XGBoost initially, MLflow registry, chronological evaluation, model monitoring.
- **Observability:** structured logs, metrics, tracing, error tracking and audit events.

## Request flow

1. Client authenticates and selects a household.
2. API authorizes membership and validates payload.
3. Domain service writes normalized records and audit event.
4. Analytics service computes deterministic metrics.
5. Forecast service checks data sufficiency before invoking a model.
6. AI gateway receives only necessary, permissioned and minimized context; calls tools for calculations.
7. Analysis service stores immutable input snapshot, calculation version, model version and output.

## Deployment topology

Cloud load balancer / TLS → web frontend + API containers → managed PostgreSQL, Redis and object storage. Worker containers process asynchronous tasks. Secrets are injected from a cloud secret manager. CI/CD runs lint, unit/integration tests, migration checks, image scan and deployment approval.

## Mobile strategy

React Native with Expo shares TypeScript domain types and API contracts with the web app. No separate financial calculation implementation in the mobile client. Offline entry can be considered later with encrypted local storage and conflict resolution.

## Security boundaries

The MVP is a local demo and does not implement production authentication or household authorization. Before internet exposure: add OIDC/OAuth2, RBAC, tenant isolation tests, TLS, managed secrets, encryption, rate limits, CSRF protections where applicable, audit logs, backup/restore tests, privacy notice and penetration testing.

## Architecture decision records

- ADR-001: Modular monolith first; split services only when scale/team boundaries justify it.
- ADR-002: PostgreSQL is canonical financial store; SQLite is used only for quick local MVP.
- ADR-003: deterministic financial engine is authoritative; LLM explains but does not calculate independently.
- ADR-004: snapshot every completed analysis for reproducibility.
- ADR-005: web responsive/PWA first; native mobile clients reuse API.
