"""Orchestrator for multi-agent council planning."""
import uuid
from typing import Dict, List, Any
from datetime import datetime

from .llm import LLMClient
from .schema import Message, AgentReply
from .agents import get_specialist_agents, get_judge_agent


def build_context_string(profile: Dict[str, Any], macros: Dict[str, float]) -> str:
    """
    Build a context string from user profile and macro targets.
    
    Args:
        profile: User profile dict with sex, age, weight, height, goal, etc.
        macros: Macro targets dict with protein_g, carbs_g, fat_g, calories
    
    Returns:
        Formatted context string for agents
    """
    context = f"""
USER PROFILE:
- Sex: {profile.get('sex', 'Not specified')}
- Age: {profile.get('age', 'Not specified')} years
- Weight: {profile.get('weight_kg', 'Not specified')} kg
- Height: {profile.get('height_cm', 'Not specified')} cm
- Fitness Goal: {profile.get('goal_display', 'Not specified')}
- Activity Level: {profile.get('activity_display', 'Not specified')}
- Workout Days per Week: {profile.get('days_per_week', 'Not specified')}
- Session Duration: {profile.get('session_duration_min', 'Not specified')} minutes
- Available Equipment: {', '.join(profile.get('equipment', [])) if profile.get('equipment') else 'Not specified'}
- Dietary Preferences: {', '.join(profile.get('dietary_preferences', [])) if profile.get('dietary_preferences') else 'No restrictions'}

CALCULATED MACRO TARGETS:
- Daily Calories: {macros.get('calories', 0):.0f} kcal
- Protein: {macros.get('protein_g', 0):.1f}g ({macros.get('protein_g', 0) / profile.get('weight_kg', 1):.1f}g/kg)
- Carbohydrates: {macros.get('carbs_g', 0):.1f}g
- Fat: {macros.get('fat_g', 0):.1f}g

ADDITIONAL CONTEXT:
{profile.get('user_context', 'No additional context provided.')}

SPECIAL CONSIDERATIONS:
{profile.get('special_needs', 'None specified.')}
"""
    return context.strip()


def run_week_plan(
    profile: Dict[str, Any],
    macros: Dict[str, float],
    llm: LLMClient,
    model: str,
    temperature: float
) -> Dict[str, Any]:
    """
    Run the multi-agent council to generate a complete weekly fitness plan.
    
    This orchestrates:
    1. Strength Coach - designs workout program
    2. Nutritionist - creates meal plan
    3. Recovery Coach - provides recovery protocols
    4. Planner - schedules everything
    5. Judge - synthesizes into final cohesive plan
    
    Args:
        profile: User profile dict
        macros: Calculated macro targets
        llm: LLMClient instance
        model: Model name to use
        temperature: Sampling temperature
    
    Returns:
        Dict with run_id, profile, macros, agent_replies, judge_final, and timestamp
    """
    run_id = str(uuid.uuid4())
    timestamp = datetime.now().isoformat()
    
    # Build shared context
    context = build_context_string(profile, macros)
    
    # Phase 1: Call all specialist agents
    specialist_agents = get_specialist_agents()
    agent_replies: List[Dict[str, str]] = []
    
    for agent in specialist_agents:
        # Prepare messages for this agent
        messages = [
            Message(role="system", content=agent.system_prompt),
            Message(
                role="user", 
                content=f"{context}\n\n---\n\nBased on the above profile and macro targets, generate your expert plan. Follow the structured output format specified in your role."
            )
        ]
        
        # Call LLM
        result = llm.chat(messages=messages, model=model, temperature=temperature)
        
        # Store reply
        agent_replies.append({
            "agent_name": agent.name,
            "content": result.content
        })
    
    # Phase 2: Call Judge to synthesize
    judge_agent = get_judge_agent()
    
    # Build judge context with all agent inputs
    specialist_outputs = "\n\n---\n\n".join([
        f"## {reply['agent_name']} Recommendations:\n\n{reply['content']}"
        for reply in agent_replies
    ])
    
    judge_messages = [
        Message(role="system", content=judge_agent.system_prompt),
        Message(
            role="user",
            content=f"""ORIGINAL USER PROFILE & TARGETS:
{context}

---

SPECIALIST AGENT RECOMMENDATIONS:

{specialist_outputs}

---

As the Judge, synthesize the above specialist recommendations into ONE cohesive, user-friendly weekly fitness plan. Follow your structured output format. Resolve any conflicts, remove redundancy, and make it clear and actionable."""
        )
    ]
    
    judge_result = llm.chat(messages=judge_messages, model=model, temperature=temperature)
    
    # Return complete result
    return {
        "run_id": run_id,
        "timestamp": timestamp,
        "profile": profile,
        "macros": macros,
        "agent_replies": agent_replies,
        "judge_final": judge_result.content
    }
