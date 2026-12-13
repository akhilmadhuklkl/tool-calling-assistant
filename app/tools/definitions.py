"""Tool names, descriptions, and JSON schemas exposed to the AI model."""

from copy import deepcopy
from typing import Any

ToolDefinition = dict[str, Any]


DOCUMENT_SEARCH_TOOL: ToolDefinition = {
    "type": "function",
    "function": {
        "name": "document_search",
        "description": (
            "Search approved project documents and return relevant passages. "
            "Use this when the answer should be grounded in stored documents."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The question or search phrase to look up.",
                    "minLength": 1,
                },
                "document_scope": {
                    "type": "string",
                    "description": "Optional document collection to search.",
                    "enum": ["project", "knowledge_base"],
                    "default": "project",
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of passages to return.",
                    "minimum": 1,
                    "maximum": 10,
                    "default": 5,
                },
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    },
}


GITHUB_PROJECT_TOOL: ToolDefinition = {
    "type": "function",
    "function": {
        "name": "github_project",
        "description": (
            "Perform a safe action in the configured GitHub project repository. "
            "Use this for repository inspection or creating a draft issue."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "description": "The GitHub action to perform.",
                    "enum": ["repository_status", "list_issues", "create_issue"],
                },
                "title": {
                    "type": "string",
                    "description": "Issue title, required when action is create_issue.",
                    "minLength": 1,
                },
                "body": {
                    "type": "string",
                    "description": "Issue description, required when action is create_issue.",
                },
                "state": {
                    "type": "string",
                    "description": "Issue state filter.",
                    "enum": ["open", "closed", "all"],
                    "default": "open",
                },
            },
            "required": ["action"],
            "additionalProperties": False,
        },
    },
}


TASK_MANAGEMENT_TOOL: ToolDefinition = {
    "type": "function",
    "function": {
        "name": "task_management",
        "description": "Create, list, or complete tasks in the configured task system.",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "description": "The task action to perform.",
                    "enum": ["create", "list", "complete"],
                },
                "task_id": {
                    "type": "string",
                    "description": "Task identifier, required when completing a task.",
                },
                "title": {
                    "type": "string",
                    "description": "Task title, required when creating a task.",
                    "minLength": 1,
                },
                "due_date": {
                    "type": "string",
                    "description": "Optional due date in YYYY-MM-DD format.",
                    "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                },
            },
            "required": ["action"],
            "additionalProperties": False,
        },
    },
}


TOOL_DEFINITIONS: tuple[ToolDefinition, ...] = (
    DOCUMENT_SEARCH_TOOL,
    GITHUB_PROJECT_TOOL,
    TASK_MANAGEMENT_TOOL,
)


def tool_definitions() -> list[ToolDefinition]:
    """Return a copy of the model-facing tool definitions."""

    return [deepcopy(definition) for definition in TOOL_DEFINITIONS]
