

\# SpendSentry



\### Autonomous SaaS Cost Intelligence and Optimization Platform



SpendSentry is a multi-tenant SaaS cost intelligence platform designed to help businesses identify, investigate, verify, and reduce unnecessary software spending.



Its goal is to provide an auditable workflow for SaaS expenditure analysis, evidence-backed savings recommendations, approval workflows, and verified cost optimization.



\## Project Status



\*\*Current phase:\*\* Backend foundation and identity management.



\### Implemented



\- React + TypeScript + Vite frontend foundation.

\- FastAPI backend foundation.

\- Asynchronous SQLAlchemy database integration.

\- Organization, User, Membership, and Department models.

\- Database foreign-key enforcement.

\- Pydantic request and response schemas.

\- Argon2id password hashing and verification.

\- User creation service.

\- Organization-owner registration service.

\- Atomic registration of users, organizations, and founder memberships.

\- JWT access-token generation and verification.

\- Environment-based JWT configuration.

\- Automated backend tests.



\### Planned



\- Login and authenticated API endpoints.

\- Organization-level authorization and role-based access control.

\- SaaS invoice and expense ingestion.

\- Vendor and subscription management.

\- Evidence-backed waste detection.

\- Deterministic savings calculations.

\- LangGraph-based agent workflows.

\- Human approval and action execution.

\- Verified savings tracking.

\- Audit trails and analytics dashboard.



\## Technology Stack



| Layer | Technologies |

|---|---|

| Frontend | React, TypeScript, Vite |

| Backend | Python, FastAPI |

| Database | SQLite, SQLAlchemy 2.x |

| Validation | Pydantic v2 |

| Authentication | PyJWT |

| Password Security | Argon2id via pwdlib |

| Testing | Pytest, HTTPX |

| Configuration | Pydantic Settings |



\## Architecture



SpendSentry follows a modular monolith architecture.



```text

SpendSentry/

├── frontend/

│   └── React + TypeScript + Vite

│

├── backend/

│   ├── app/

│   │   ├── api/

│   │   ├── core/

│   │   ├── db/

│   │   ├── models/

│   │   ├── schemas/

│   │   ├── services/

│   │   └── main.py

│   │

│   ├── tests/

│   └── requirements.txt

│

└── README.md

```



\## Security Principles



\- Passwords are never stored in plaintext.

\- Passwords are hashed using Argon2id.

\- JWT signing secrets are loaded from environment configuration.

\- Initial organization registration creates the owner and membership in one database transaction.

\- Organization membership and role information are explicitly represented in the data model.

\- Financial calculations will use deterministic application logic rather than LLM-generated arithmetic.



\## Local Development



\### Backend



```powershell

cd backend



python -m venv .venv



.\\.venv\\Scripts\\Activate.ps1



pip install -r requirements.txt

```



Create `backend/.env`:



```dotenv

JWT\_SECRET\_KEY=YOUR\_GENERATED\_SECRET

```



Start the API:



```powershell

uvicorn app.main:app --reload

```



API documentation:



http://127.0.0.1:8000/docs



\### Frontend



```powershell

cd frontend



npm install



npm run dev

```



Frontend development server:



http://localhost:5173/



\## Testing



Run backend tests:



```powershell

cd backend



python -m pytest tests/ -v

```



\*\*Current verified result:\*\* 12 passing backend tests.



\## Product Principles



1\. \*\*Evidence before recommendations\*\* — findings must be supported by relevant data.

2\. \*\*Deterministic financial calculations\*\* — financial results must be reproducible.

3\. \*\*Human authorization\*\* — consequential actions require appropriate approval.

4\. \*\*Tenant isolation\*\* — organizations must not access each other's data.

5\. \*\*Auditable operations\*\* — important decisions and actions must be traceable.

6\. \*\*Verified savings\*\* — projected savings must not be misrepresented as realized savings.



\## License



License to be determined.



