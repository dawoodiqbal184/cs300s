import json

# 1. THE TOOLS (Standard Python functions)
def get_server_load(server_name: str) -> str:
    db = {"alpha": "92% CPU", "beta": "14% CPU"}
    return db.get(server_name, "Server not found")

# Dispatch table: maps string names to function references
TOOLS = {
    "get_server_load": get_server_load
}

# 2. THE BRAIN (Simulating an LLM API call)
def llm_brain(prompt: str) -> str:
    if "alpha" in prompt.lower():
        return '{"tool": "get_server_load", "arg": "alpha"}'
    return '{"tool": null, "reply": "I can answer this without tools."}'

# 3. THE AGENT RUNTIME (Think -> Act -> Observe)
def run_agent(user_input: str) -> str:
    decision = json.loads(llm_brain(user_input))
    
    if decision["tool"]:
        tool_func = TOOLS[decision["tool"]]
        observation = tool_func(decision["arg"])
        return f"[Agent Action] Ran {decision['tool']} -> Result: {observation}"
        
    return decision["reply"]

print(run_agent("What is the load on alpha?"))