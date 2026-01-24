# HR Agent Prototype (Programming Exercise)

This repo implements the **HR Agent Prototype** described in `programming_exercise.docx`:
- HR agent core for HR queries
- OpenAI-style `/v1/completions` API
- Pluggable LLM abstraction (`DUMMY` and OpenAI-compatible)
- OAuth2 login via **Keycloak** (supports GitHub through Keycloak Identity Provider)
- Secure server-side storage of OAuth tokens (encrypted) with a session cookie that stores only a signed `sid`
- Mocked SuccessFactors functions (no real SAP integration)
- Unit tests for mocked SuccessFactors functions
- Demo script and setup instructions

## Architecture

```mermaid
flowchart LR
  U[User / UI / CLI] -->|HTTP| API[FastAPI /v1/completions]
  U -->|Login| API
  API -->|Redirect| KC[Keycloak (OIDC)]
  KC -->|Federation| GH[GitHub OAuth App]
  API -->|Function calls| SF[Mock SuccessFactors]
  API -->|Optional| LLM[LLM Provider]
  API -->|Encrypt tokens| DB[(SQLite: session_tokens)]
```

## Key requirements mapping

- **HR Agent Core**: `app/agent/hr_agent.py`
- **OpenAI-style API**: `POST /v1/completions` in `app/api/routes.py`
- **LLM abstraction**: `app/llm/*` (swap via `LLM_PROVIDER`)
- **OAuth2 Login w/ Keycloak**: `app/auth/*`
- **Provider support (GitHub)**: configure in Keycloak (Identity Providers → GitHub). See below.
- **Secure token storage**:
  - Cookie stores only signed `sid` (`hr_session` cookie)
  - Tokens encrypted at rest using Fernet (`TOKEN_ENC_KEY`) and stored in SQLite table `session_tokens`
- **SuccessFactors mocks**: `app/successfactors/client.py`
- **Tests**: `tests/test_successfactors.py`
- **Demo script**: `scripts/demo.sh`

---

## Run locally (Docker)

### Prereqs
- Docker + docker compose
- `jq` (for bootstrap + demo script)
- Python 3 (for bootstrap script to generate secrets)

### 1) Start Keycloak + Postgres
```bash
docker compose up -d postgres keycloak
```

### 2) Bootstrap Keycloak realm/client and generate `.env`
This script:
- Creates realm `hr` if missing
- Creates confidential client `hr-agent` if missing
- Generates client secret
- Generates `SESSION_SECRET` and `TOKEN_ENC_KEY`
- Writes `.env` (gitignored)

```bash
./scripts/bootstrap_keycloak.sh
```

### 3) Start the API
```bash
docker compose up -d --build
```

### 4) Verify
```bash
curl http://localhost:8000/healthz
```

Open Swagger:
- http://localhost:8000/docs

Login flow (when `REQUIRE_AUTH=true`):
- http://localhost:8000/auth/login

---

## Configure GitHub as the OAuth provider (Keycloak)

This project authenticates users via **Keycloak**. To satisfy the requirement *“Support at least one provider (GitHub)”*:

1. Create a GitHub OAuth App in GitHub:
   - Set Callback URL to:
     `http://localhost:8080/realms/hr/broker/github/endpoint`
     (Keycloak shows the exact callback when you add the provider)
2. In Keycloak Admin Console:
   - http://localhost:8080 (admin/admin)
   - Realm: `hr`
   - Identity Providers → Add provider → GitHub
   - Fill GitHub client id/secret, save
3. Try login:
   - http://localhost:8000/auth/login

---

## Usage examples

### Org members
```bash
curl -X POST http://localhost:8000/v1/completions   -H "Content-Type: application/json"   -d '{"model":"dummy","prompt":"Tell me members of my organization based on my UID.","max_tokens":220,"user":"u12345"}'
```

### Team capex
```bash
curl -X POST http://localhost:8000/v1/completions   -H "Content-Type: application/json"   -d '{"model":"dummy","prompt":"Tell me capex for my team including comp, bonus etc. for last year.","max_tokens":220,"user":"u12345"}'
```

### Leave balance
```bash
curl -X POST http://localhost:8000/v1/completions   -H "Content-Type: application/json"   -d '{"model":"dummy","prompt":"Can you tell me what is my leave balance, using function calls?","max_tokens":220,"user":"u12345"}'
```

Or run the demo script:
```bash
./scripts/demo.sh
```

---

## Run tests (optional)

If you want to run unit tests locally (outside Docker):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

---

## Notes / production hardening ideas
- Use TLS and set `COOKIE_SECURE=true` in production
- Store `TOKEN_ENC_KEY` and Keycloak client secret in a secrets manager (Vault / AWS Secrets Manager)
- Use Postgres for session storage instead of SQLite for production
- Add token refresh flow and session expiry policies
