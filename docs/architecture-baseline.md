# Architecture baseline — Phase 1

- Local Windows Python CLI; no server deployment for the CLI.
- UCTP v1 is the stable, provider-neutral request/response boundary.
- Provider and execution adapters are interfaces; the core does not depend on a model SDK.
- SQLite stores non-secret metadata only.
- Secrets must be handled by a Windows-protected credential-storage implementation; never log or persist raw credentials.
- Temporary sessions are the default. Persistent session reuse requires explicit authorization.
- This baseline validates requests and defines interfaces only. Website execution is intentionally not enabled yet.
- No CAPTCHA/MFA/access-control bypass, no permission escalation, and no blind retries for consequential actions.
