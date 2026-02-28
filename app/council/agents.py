"""Agent configurations for the workout coach council."""
from typing import List
from .schema import AgentConfig
from .prompts import (
    SYSTEM_STRENGTH_COACH,
    SYSTEM_NUTRITIONIST,
    SYSTEM_RECOVERY_COACH,
    SYSTEM_PLANNER,
    SYSTEM_JUDGE
)


def get_specialist_agents() -> List[AgentConfig]:
    """
    Get the 4 specialist agents that provide domain expertise.
    
    Returns:
        List of AgentConfig for Strength, Nutrition, Recovery, and Planning agents
    """
    return [
        AgentConfig(
            name="Strength Coach",
            system_prompt=SYSTEM_STRENGTH_COACH
        ),
        AgentConfig(
            name="Nutritionist",
            system_prompt=SYSTEM_NUTRITIONIST
        ),
        AgentConfig(
            name="Recovery Coach",
            system_prompt=SYSTEM_RECOVERY_COACH
        ),
        AgentConfig(
            name="Planner",
            system_prompt=SYSTEM_PLANNER
        )
    ]


def get_judge_agent() -> AgentConfig:
    """
    Get the Judge agent that synthesizes specialist recommendations.
    
    Returns:
        AgentConfig for the Judge agent
    """
    return AgentConfig(
        name="Judge",
        system_prompt=SYSTEM_JUDGE
    )


def get_all_agents() -> List[AgentConfig]:
    """
    Get all agents (specialists + judge).
    
    Returns:
        List of all AgentConfig objects
    """
    return get_specialist_agents() + [get_judge_agent()]
