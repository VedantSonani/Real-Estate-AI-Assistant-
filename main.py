from Graph.graph import get_agent
import uuid
from langgraph.types import Command
from langchain.messages import HumanMessage, AIMessage

agent = get_agent()

thread_id = uuid.uuid4()

config = {"configurable": {"thread_id": thread_id}}

is_interrupted = False

while True:
    if not is_interrupted:
        user_input = input("\nUser: ")
        if user_input.lower() in ["exit", "quit"]:
            print("Exiting the chat. Goodbye!")
            break

        input_state = {"messages" : [HumanMessage(content=user_input)]}
    
    
    is_interrupted = False
    response = agent.invoke(input_state, config=config)

    if interrupt_info:= response.get("__interrupt__", False):
        print("Agent interrupted for tool call. Awaiting user response...")
        is_interrupted = True

        print("Interrupt Info at 0:", interrupt_info[0].value)
        print("Interrupt Info at -1:", interrupt_info[-1].value)

        user_input = input(interrupt_info[-1].value)
        input_state = Command(resume=user_input)
        continue

    print("Bot: ", response["messages"][-1].content)

     