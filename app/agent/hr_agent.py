# app/agent/hr_agent.py
from __future__ import annotations

from datetime import datetime
from typing import List

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

from app.llm.factory import get_chat_model
from app.successfactors.client import SuccessFactorsClient


class HRAgent:
    """
    Tool-calling HR Agent (LangGraph ReAct).
    - Model decides which tool to call
    - LLM provider is supplied by app.llm.factory.get_chat_model()
    """

    def __init__(self) -> None:
        self.sf = SuccessFactorsClient()
        self.model = get_chat_model()
        self.graph = create_react_agent(self.model, self._tools())

    def _tools(self) -> List:
        sf = self.sf

        @tool
        def get_org_members(uid: str) -> str:
            """Fetch organization members (name, uid, title) for a given employee uid."""
            members = sf.get_org_members_by_uid(uid)
            if not members:
                return f"No organization members found for UID={uid}."
            lines = ["Organization members:"]
            for m in members:
                name = m.get("name", "Unknown")
                mid = m.get("uid", "Unknown")
                title = m.get("title", "Unknown")
                lines.append(f"- {name} ({mid}), {title}")
            return "\n".join(lines)

        @tool
        def get_team_capex(uid: str, year: int | None = None) -> str:
            """Fetch team capex for a given employee uid and year. If year is not provided, defaults to last year."""
            if year is None:
                year = datetime.utcnow().year - 1
            capex = sf.get_team_capex(uid, year=year)
            currency = capex.get("currency", "")
            return (
                f"Team capex for {capex.get('year', year)} (UID={uid})\n"
                f"- Headcount: {capex.get('headcount')}\n"
                f"- Total comp: {currency} {capex.get('comp_total')}\n"
                f"- Total bonus: {currency} {capex.get('bonus_total')}"
            )

        @tool
        def get_leave_balance(uid: str) -> str:
            """Fetch leave balance (annual + sick) for a given employee uid."""
            leave = sf.get_leave_balance(uid)
            return (
                f"Leave balance (as of {leave.get('as_of')}) for UID={uid}:\n"
                f"- Annual leave remaining: {leave.get('annual_leave_remaining')}\n"
                f"- Sick leave remaining: {leave.get('sick_leave_remaining')}"
            )

        return [get_org_members, get_team_capex, get_leave_balance]

    async def answer(self, prompt: str, uid: str) -> str:
        """
        Run the tool-calling agent.
        The model will call tools when needed and respond with a final answer.
        """
        system = SystemMessage(
            content=(
                "You are an HR assistant.\n"
                "You have tools to fetch:\n"
                "1) organization members\n"
                "2) team capex\n"
                "3) leave balance\n"
                "Use tools whenever the question requires real HR data.\n"
                "If the question is unrelated, answer normally and briefly.\n"
                "Do NOT ask for the user's UID; it is provided.\n"
            )
        )
        human = HumanMessage(content=f"User UID: {uid}\nUser question: {prompt}")

        result = await self.graph.ainvoke({"messages": [system, human]})
        msgs = result.get("messages", [])
        if not msgs:
            return "Sorry, I couldn't generate a response."
        return msgs[-1].content
