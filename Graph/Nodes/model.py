from langchain_core.messages import SystemMessage

from App.app import App
from Graph.state import State
from Graph.prompt import AGENT_PROMPT
from Graph.Nodes.read_estate_tools import Tools

SYSTEM_PROMPT = ""

def chat_node(state: State) -> State:
    # get the messages from the state
    messages = state["messages"]

    gpt_model_with_tools = App.gpt41_mini.bind_tools(Tools.get_tool_list())
    
    response = gpt_model_with_tools.invoke([SystemMessage(content=AGENT_PROMPT)] + messages)
    
    return {"messages": [response]}