# Security and privacy

ResearchMate AI is intended for a single user on a trusted machine. Keep both development servers bound to loopback. Publishing the source does not make the service safe to expose publicly.

## Data and access

- Uploaded PDFs, extracted text, vector indexes and chat history are stored locally. Deleting a paper leaves saved conversations intact.
- Remote generation sends selected excerpts, questions and potentially conversation history to the configured provider. Check document permissions before enabling it.
- Keep secrets in environment variables or a local `backend/.env`. Never put credentials in frontend variables, URLs or shared screenshots.
- Authentication is disabled by default. Setting `API_ACCESS_TOKEN` requires a bearer token for documents, generation, conversations, comparisons and settings. Health and benchmark endpoints remain public. The bundled UI does not supply this token.
- Settings changes affect the entire server process. Only trusted users should be able to set model names or provider URLs. HTTP scheme validation alone does not prevent requests to internal hosts.

## Safeguards and limits

The backend checks file extension, size and PDF signature, rejects encrypted documents, validates resource identifiers and restricts storage paths. Uploads are read into memory before the size check. These checks do not detect malware.

Prompt instructions and pattern filters reduce some indirect prompt injection risks. Treat generated text as untrusted and verify citations against the original paper.

A shared deployment needs per-user authentication and document authorization, tenant isolation, administrator-only configuration, restricted outbound requests, HTTPS, explicit CORS origins, request limits, timeouts and file scanning.
