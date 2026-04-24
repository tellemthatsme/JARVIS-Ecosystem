import operator
from typing import Annotated, Sequence, TypedDict, Union

from langchain_ollama import ChatOllama
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, END
from loguru import logger

# J.A.R.V.I.S. Agentic Workflow using LangGraph and Local Ollama
# This satisfies the requirement for "Agentic Workflows" extracted from the LangGraph tutorial.

class AgentState(TypedDict):
    """The state of the agentic graph."""
    messages: Annotated[Sequence[BaseMessage], operator.add]

class JarvisAgent:
    def __init__(self, model_name="huihui_ai/qwen2.5-coder-abliterate:7b"):
        logger.info(f"Initializing LangGraph Agent with local brain: {model_name}")
        self.llm = ChatOllama(model=model_name, temperature=0)
        self.graph = self._build_graph()

    def _build_graph(self):
        """Constructs the agentic state machine."""
        workflow = StateGraph(AgentState)

        # 1. Add Nodes
        workflow.add_node("agent", self._call_llm)
        workflow.add_node("tools", self._execute_tool_logic) # Placeholder for actual tools

        # 2. Add Edges (Logic Flow)
        workflow.set_entry_point("agent")
        
        # Simple logic: agent -> tool -> agent or agent -> end
        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {
                "continue": "tools",
                "end": END
            }
        )
        workflow.add_edge("tools", "agent")

        return workflow.compile()

    def _call_llm(self, state: AgentState):
        """Node: Ask the local LLM for the next step."""
        messages = state['messages']
        logger.info("J.A.R.V.I.S. is thinking...")
        response = self.llm.invoke(messages)
        return {"messages": [response]}

    def _execute_tool_logic(self, state: AgentState):
        """Node: Simulate tool execution (Desktop/Sysadmin)."""
        logger.info("J.A.R.V.I.S. is executing an internal tool logic...")
        # In production, this maps to desktop_agent.py or sysadmin.py
        return {"messages": [AIMessage(content="Tool execution simulation successful.")]}

    def _should_continue(self, state: AgentState):
        """Conditional Edge: Decide whether to loop or stop."""
        last_message = state['messages'][-1]
        # Basic logic: if LLM output contains 'DONE', we stop.
        if "DONE" in last_message.content.upper():
            return "end"
        return "continue"

    async def run(self, user_input: str):
        """Executes the graph for a given user prompt."""
        logger.info(f"Starting Agentic Workflow for: {user_input}")
        initial_state = {"messages": [HumanMessage(content=user_input)]}
        
        # Stream the graph execution
        async for output in self.graph.astream(initial_state):
            for key, value in output.items():
                logger.info(f"Node '{key}' completed.")
        
        return "Task processed through agentic graph."

if __name__ == "__main__":
    import asyncio
    jarvis_brain = JarvisAgent()
    # asyncio.run(jarvis_brain.run("Help me analyze my local python environment. Reply with DONE when finished."))
