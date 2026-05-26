from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from App.app import App
from Graph.Nodes import chat_node, document_embedding_node, Tools
from Graph.state import State

def check_documents(state: State):
    # check if documents have been updated
    # if updated, return "documents_updated"
    # else, return "documents_not_updated"
    return "documents_updated"

def get_agent():
    # define the graph
    graph = StateGraph(State)

    # add nodes
    graph.add_node("model", chat_node)
    graph.add_node("doc_embedding", document_embedding_node)
    graph.add_node("tools", ToolNode(Tools.get_tool_list()))

    # add edges
    graph.add_conditional_edges(START, check_documents, {"documents_updated" : "doc_embedding", "documents_not_updated" : "model"})
    graph.add_edge("doc_embedding", "model")
    graph.add_conditional_edges("model", tools_condition)
    graph.add_edge("tools", "model")

    # compile the graph 
    agent = graph.compile(checkpointer=App.sqlite_saver)

    # # visualize the graph
    print(agent.get_graph().draw_ascii())
    image_data = agent.get_graph().draw_mermaid_png()
    with open("langgraph-agent/interview_graph.png", "wb") as f:
        f.write(image_data)

    return agent

