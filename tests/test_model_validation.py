"""Validation tests for core message, response, and tool models."""

from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.models.messages import IncomingMessage, Platform
from app.models.responses import OutgoingResponse
from app.models.tools import DocumentSearchArgs, GitHubProjectArgs, TaskManagementArgs


def test_incoming_message_requires_identifiers():
    with pytest.raises(ValidationError):
        IncomingMessage(
            platform=Platform.WHATSAPP,
            external_message_id="",
            conversation_id="conversation-1",
            sender_id="sender-1",
            text="Hello",
            received_at=datetime.now(timezone.utc),
        )


def test_incoming_message_rejects_oversized_text():
    with pytest.raises(ValidationError):
        IncomingMessage(
            platform=Platform.INSTAGRAM,
            external_message_id="message-1",
            conversation_id="conversation-1",
            sender_id="sender-1",
            text="x" * 10_001,
            received_at=datetime.now(timezone.utc),
        )


def test_outgoing_response_requires_text():
    with pytest.raises(ValidationError):
        OutgoingResponse(
            platform=Platform.LINKEDIN,
            conversation_id="conversation-1",
            recipient_id="member-1",
            text="",
        )


def test_document_search_limits_results():
    with pytest.raises(ValidationError):
        DocumentSearchArgs(query="architecture", max_results=11)


def test_github_create_issue_requires_title():
    with pytest.raises(ValidationError):
        GitHubProjectArgs(action="create_issue")


def test_task_completion_requires_task_id():
    with pytest.raises(ValidationError):
        TaskManagementArgs(action="complete")
