import json

# 1. THE TOOLS (Standard Python functions)
def get_server_load(server_name: str) -> str:   #function that takes a string type argument "(server_name: str)" tells the name of parameter and "-> str" tells the return type
    db = {"alpha": "92% CPU", "beta": "14% CPU"} # A dictionary created that works on principle {key : value , key : value }
    return db.get(server_name, "Server not found")  # .get function takes key and serach for its value in dictionary if found returns the actual value if not returns the 2nd argument "Server not found"

# Dispatch table: maps string names to function references
TOOLS = {  # Another dictionary where key is a text string and value is a pointer to a function
    "get_server_load": get_server_load
}

# 2. THE BRAIN (Simulating an LLM API call)
def llm_brain(prompt: str) -> str:
    if "alpha" in prompt.lower(): # decision statement if "alpha" found in the parameter prompt then returns a JSON string
        return '{"tool": "get_server_load", "arg": "alpha"}' # A JSON string that tells the program to run function get_server_load with argument alpha 
    return '{"tool": null, "reply": "I can answer this without tools."}' #if alpha not found in prompt returns the Json string thatcalss no tool with return statemnt i cant answer that 

# 3. THE AGENT RUNTIME (Think -> Act -> Observe)
def run_agent(user_input: str) -> str:
    decision = json.loads(llm_brain(user_input))
    
    if decision["tool"]:
        tool_func = TOOLS[decision["tool"]]
        observation = tool_func(decision["arg"])
        return f"[Agent Action] Ran {decision['tool']} -> Result: {observation}"
        
    return decision["reply"]


def run_agent(user_input: str) -> str:
    # 1. Get the dictionary from the brain
    # Example: decision = {"tools": "readMemory", "args": "user_name"}
    decision = json.loads(llm_brain(user_input))
    
    # 2. Pull the values out into simple variables
    tool_name = decision["tools"]   # Holds the string: "readMemory"
    arg_value = decision["args"]    # Holds the string: "user_name"
    
    # 3. Check if a tool was requested
    if tool_name != None:
        # 4. Look up the function in TOOLS using tool_name
        tool_func = TOOLS[tool_name]        # Same as: TOOLS["readMemory"] -> gives readMemory
        
        # 5. Call that function with arg_value
        observation = tool_func(arg_value)  # Same as: readMemory("user_name") -> gives "Alex"
        
        return f"Result: {observation}"
        
    return decision["reply"]

print(run_agent("What is the load on alpha?"))