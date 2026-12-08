"""Agentic Workflow Templates for HanzoAI Flow.

This module provides three starter agentic workflow templates:
1. RAG (Retrieval-Augmented Generation) - Query external knowledge bases
2. Router - Classify and route tasks to specialized agents
3. Tool Agent - Execute tools with reasoning and fallbacks
"""

import json
from typing import Any, Callable, Dict, List, Optional


class RAGWorkflow:
    """Retrieval-Augmented Generation workflow template."""
    
    def __init__(self, retriever: Callable, llm: Callable):
        self.retriever = retriever
        self.llm = llm
    
    async def execute(self, query: str) -> Dict[str, Any]:
        """Execute RAG: retrieve context, then generate response."""
        docs = await self.retriever(query)
        context = "\n".join([doc.get("text", "") for doc in docs])
        response = await self.llm(
            f"Context:\n{context}\n\nQuery: {query}"
        )
        return {"query": query, "context": context, "response": response}


class RouterWorkflow:
    """Router workflow template for task classification and routing."""
    
    def __init__(self, classifier: Callable, agents: Dict[str, Callable]):
        self.classifier = classifier
        self.agents = agents
    
    async def execute(self, task: str) -> Dict[str, Any]:
        """Classify task, route to appropriate agent."""
        route = await self.classifier(task)
        agent_name = route.get("agent", "default")
        agent_fn = self.agents.get(agent_name)
        
        if not agent_fn:
            return {"error": f"Agent {agent_name} not found"}
        
        result = await agent_fn(task)
        return {"task": task, "route": route, "result": result}


class ToolAgent:
    """Tool agent workflow template with reasoning and fallbacks."""
    
    def __init__(self, reasoner: Callable, tools: Dict[str, Callable]):
        self.reasoner = reasoner
        self.tools = tools
    
    async def execute(self, objective: str, max_retries: int = 3) -> Dict[str, Any]:
        """Reason about objective, select and execute tools, handle fallbacks."""
        attempts = []
        
        for attempt in range(max_retries):
            reasoning = await self.reasoner(objective, attempts)
            tool_name = reasoning.get("tool")
            tool_input = reasoning.get("input", {})
            
            if not tool_name or tool_name not in self.tools:
                attempts.append({
                    "attempt": attempt + 1,
                    "reasoning": reasoning,
                    "status": "tool_not_found"
                })
                continue
            
            try:
                tool_result = await self.tools[tool_name](tool_input)
                attempts.append({
                    "attempt": attempt + 1,
                    "tool": tool_name,
                    "result": tool_result,
                    "status": "success"
                })
                return {"objective": objective, "attempts": attempts}
            except Exception as e:
                attempts.append({
                    "attempt": attempt + 1,
                    "tool": tool_name,
                    "error": str(e),
                    "status": "failed"
                })
        
        return {"objective": objective, "attempts": attempts, "status": "exhausted"}


if __name__ == "__main__":
    print("HanzoAI Flow Agentic Workflow Templates")
    print(f"RAG: {RAGWorkflow.__doc__}")
    print(f"Router: {RouterWorkflow.__doc__}")
    print(f"ToolAgent: {ToolAgent.__doc__}")
