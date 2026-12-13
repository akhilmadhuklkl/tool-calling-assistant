import pytest
from app.models.messages import Platform
from app.models.responses import OutgoingResponse
from pydantic import ValidationError


@pytest.mark.parametrize("field", ["conversation_id", "recipient_id", "text"])
def test_outgoing_response_rejects_blank_text_fields(field):
    values = {
        "platform": Platform.WHATSAPP,
        "conversation_id": "conversation-1",
        "recipient_id": "recipient-1",
        "text": "Hello",
    }
    values[field] = "   "

    with pytest.raises(ValidationError):
        OutgoingResponse(**values)
