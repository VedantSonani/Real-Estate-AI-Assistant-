from typing_extensions import TypedDict
from typing import List, Annotated
from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages

class State (TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    context : List[dict]
    