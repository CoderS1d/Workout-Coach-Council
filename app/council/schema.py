"""Data models for multi-agent council."""
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class Message(BaseModel):
    """Chat message with role and content."""
    role: str = Field(..., description="Message role: system, user, or assistant")
    content: str = Field(..., description="Message content text")


class LLMResult(BaseModel):
    """Result from LLM generation."""
    content: str = Field(..., description="Generated text content")
    provider: str = Field(..., description="LLM provider (e.g., 'ollama', 'deepseek')")
    model: str = Field(..., description="Model name used")
    meta: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class AgentConfig(BaseModel):
    """Configuration for a council agent."""
    name: str = Field(..., description="Agent name/role (e.g., 'Strength Coach')")
    system_prompt: str = Field(..., description="System prompt defining agent behavior and output format")


class AgentReply(BaseModel):
    """Reply from a council agent."""
    agent_name: str = Field(..., description="Name of the agent that generated this reply")
    content: str = Field(..., description="Agent's response content (markdown formatted)")

