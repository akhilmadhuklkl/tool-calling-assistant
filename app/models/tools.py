"""Validated argument models for assistant tools."""

from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, Field, model_validator


class DocumentSearchArgs(BaseModel):
    """Arguments for searching approved documents."""

    query: str = Field(min_length=1)
    document_scope: Literal["project", "knowledge_base"] = "project"
    max_results: int = Field(default=5, ge=1, le=10)


class GitHubProjectArgs(BaseModel):
    """Arguments for safe GitHub project actions."""

    action: Literal["repository_status", "list_issues", "create_issue"]
    title: str | None = Field(default=None, min_length=1)
    body: str | None = None
    state: Literal["open", "closed", "all"] = "open"

    @model_validator(mode="after")
    def validate_action_arguments(self) -> "GitHubProjectArgs":
        if self.action == "create_issue" and not self.title:
            raise ValueError("title is required when action is create_issue")
        if self.action != "create_issue" and (self.title or self.body):
            raise ValueError("title and body are only allowed for create_issue")
        return self


class TaskManagementArgs(BaseModel):
    """Arguments for task-management actions."""

    action: Literal["create", "list", "complete"]
    task_id: str | None = Field(default=None, min_length=1)
    title: str | None = Field(default=None, min_length=1)
    due_date: date | None = None

    @model_validator(mode="after")
    def validate_action_arguments(self) -> "TaskManagementArgs":
        if self.action == "create" and not self.title:
            raise ValueError("title is required when action is create")
        if self.action == "complete" and not self.task_id:
            raise ValueError("task_id is required when action is complete")
        if self.action == "list" and (self.task_id or self.title or self.due_date):
            raise ValueError("list does not accept task_id, title, or due_date")
        if self.action == "complete" and (self.title or self.due_date):
            raise ValueError("complete does not accept title or due_date")
        if self.action == "create" and self.task_id:
            raise ValueError("create does not accept task_id")
        return self


ToolArguments = Annotated[
    DocumentSearchArgs | GitHubProjectArgs | TaskManagementArgs,
    Field(discriminator="action"),
]


TOOL_ARGUMENT_MODELS = {
    "document_search": DocumentSearchArgs,
    "github_project": GitHubProjectArgs,
    "task_management": TaskManagementArgs,
}


def validate_tool_arguments(tool_name: str, arguments: dict) -> BaseModel:
    """Validate raw model arguments against the selected tool's schema."""

    model = TOOL_ARGUMENT_MODELS.get(tool_name)
    if model is None:
        raise ValueError(f"Unknown tool: {tool_name}")
    return model.model_validate(arguments)
