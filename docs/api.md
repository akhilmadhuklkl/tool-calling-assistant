# Local API Reference

The API is exposed by the FastAPI application during local development.

## Health

```text
GET /health
```

Response:

```json
{"status":"ok"}
```

This checks process availability only.

## Diagnostics

```text
GET /diagnostics
```

Returns safe runtime metadata such as the Python version, configured model name,
environment name, timeout and retry settings, tool-result limits, and
conversation-history bounds. API keys and access tokens are never included.

## Readiness

```text
GET /ready
```

Returns HTTP 200 when the minimum assistant configuration is present. It returns HTTP 503 when required configuration is missing.

Example not-ready response:

```json
{
  "status": "not_ready",
  "missing": ["GEMINI_API_KEY"]
}
```

## Integration status

```text
GET /integration-status
```

Reports which Gemini, WhatsApp, Instagram, and LinkedIn configuration values
are present. It returns names of missing settings, never their secret values,
and is intended for local or protected operational checks.

## Local chat

```text
POST /chat
```

Request:

```json
{"message":"Search the project docs","conversation_id":"local-console"}
```

Successful responses include the assistant text and optional tool activity:

```json
{
  "conversation_id":"local-console",
  "text":"Here is what I found...",
  "platform":"whatsapp",
  "metadata":{"tools_called":"document_search"}
}
```

The endpoint returns HTTP 503 when the Gemini-backed assistant is unavailable.
Tool names and arguments are validated before execution; backend error details
are not returned to the browser.

## WhatsApp webhook verification

```text
GET /webhooks/whatsapp?hub.mode=subscribe&hub.verify_token=TOKEN&hub.challenge=CHALLENGE
```

The configured `WHATSAPP_VERIFY_TOKEN` must match the supplied token. A successful request returns the challenge as plain text.

## WhatsApp webhook receiver

```text
POST /webhooks/whatsapp
```

Required header:

```text
X-Hub-Signature-256: sha256=...
```

The signature is verified with `META_APP_SECRET`. Invalid or missing signatures return HTTP 403.
When a WhatsApp processing service is attached to the FastAPI application, the
verified JSON event is dispatched to it and processing counts are returned.
Without a configured service, the endpoint returns `{"status":"received"}`.
Malformed or non-object JSON returns HTTP 400 after signature validation.
If the attached processor fails, the endpoint returns HTTP 503 with a generic
temporary-unavailability message.

## Instagram webhook verification

```text
GET /webhooks/instagram?hub.mode=subscribe&hub.verify_token=TOKEN&hub.challenge=CHALLENGE
```

The configured `INSTAGRAM_VERIFY_TOKEN` must match the supplied token.

## Instagram webhook receiver

```text
POST /webhooks/instagram
```

The request requires the same `X-Hub-Signature-256` header format and is verified with `META_APP_SECRET`.
Verified events are dispatched to an attached Instagram processing service when
configured; otherwise the endpoint acknowledges receipt. Malformed JSON returns
Malformed or non-object JSON returns HTTP 400 after signature validation.
Processor failures return HTTP 503 without exposing internal error details.

## LinkedIn event boundary

```text
GET /integrations/linkedin/authorize?state=STATE
```

Returns the approved LinkedIn OAuth authorization URL when non-blank client ID
and redirect URI values are configured. Missing configuration returns HTTP 503.
The caller must generate and validate the required 1–256 character,
non-blank OAuth state value.

After the provider redirects back with an approved code, the LinkedIn client
can exchange it through the official token endpoint using the configured client
ID, client secret, and redirect URI, all of which must be non-blank. Tokens
must remain in protected secret storage and are never returned by diagnostics.
The exchange also validates that the provider returns a non-empty
`access_token` before the response is accepted. OAuth state and authorization
codes must be non-blank; authorization codes may be no longer than 2,048
characters. Published text is limited to 10,000 characters.

Platform response clients similarly require successful API responses to be JSON
objects before returning them to application code.

```text
POST /integrations/linkedin/share
```

Accepts `author_urn`, `text`, and `confirmed`. The request must set
`confirmed` to `true`; otherwise it returns HTTP 400. Sharing requires an
injected configured LinkedIn client and is limited to explicitly confirmed
posts. The author URN is limited to 512 characters and post text to 10,000
characters. Missing configuration returns HTTP 503; provider failures return
HTTP 503 with a generic temporary-unavailability message.

```text
POST /webhooks/linkedin
```

Generic personal-message webhook automation is not enabled. The endpoint returns HTTP 501 to make this limitation explicit. Approved LinkedIn capabilities are handled through OAuth and explicitly confirmed post sharing.

## Interactive documentation

When the local server is running, FastAPI also provides:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
