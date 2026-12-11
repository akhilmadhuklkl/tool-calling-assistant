# Local Webhook Fixtures

The repository contains sample webhook payloads for local parser and integration testing:

- `tests/fixtures/whatsapp_text_message.json`
- `tests/fixtures/instagram_text_message.json`

These fixtures contain synthetic IDs and messages. They do not represent real users, credentials, or live platform events.

Example loading pattern:

```python
import json
from pathlib import Path

fixture_path = Path("tests/fixtures/whatsapp_text_message.json")
payload = json.loads(fixture_path.read_text(encoding="utf-8"))
```

The fixtures are intentionally limited to text messages supported by the current MVP. Status events, reactions, media, and unsupported message types should be covered by separate tests as those capabilities are added.
