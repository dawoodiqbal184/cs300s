import json

def multiply(a: int, b: int) -> int:
    return a * b


def readMemory(key : str) -> str:
    memory = {"user_name" : "Alex" , "Goal" : "AI architect"}
    return memory.get(key , "user not found")


TOOLS = {"multiply" : multiply , "readMemory" : readMemory}


def llmBrain(prompt : str) -> str:
    if "multiply" in prompt.lower() :
        return '{"tools" : "multiply" , "args" : [6 , 7]}'
    elif "readmemory" in prompt.lower():
        return '{"tools" : "readMemory" , "args" : ["user_name"]}'
    return '{"tools" : null , "reply" : "I cant answer that"}'


def run_agent(user_input : str) -> str:
    # 1st Call to llmBrain: Decide which tool to use
    decision = json.loads(llmBrain(user_input))
    tool_name = decision["tools"]
    
    if tool_name != None :
        args_value = decision["args"]
        tool_fun = TOOLS[tool_name]
        observation = tool_fun(*args_value)
        
        # --- NEW LINES (Replacing Line 10) ---
        new_prompt = f"{user_input} | Observation: {observation}"
        second_decision = json.loads(llmBrain(new_prompt))
        return second_decision["reply"]
        
    return decision["reply"]


print(run_agent("Please multiply these numbers"))
print(run_agent("Please readmemory for me"))