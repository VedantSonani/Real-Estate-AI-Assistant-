LangGraph Real Estate Agent
===========================

Overview
--------
This project is a LangGraph-based assistant for Shah Griha Realty. It routes user queries through a stateful graph that can embed knowledge PDFs, call listing and EMI tools, and respond with an Azure OpenAI chat model. The runtime stores graph state in SQLite and uses Pinecone for vector search.

How It Works
------------
- The graph starts by checking whether knowledge documents need embedding, and if so it runs the embedding node before responding.
- The model node binds tool calls and uses the system prompt to enforce domain rules and tool usage.
- Tool calls can fetch listings, calculate EMIs, or search the knowledge base; results are fed back into the model response.
- The chat loop in [main.py](main.py) supports interruptions for tool calls and resumes once the user confirms.

Key Files
---------
- Entry point: [main.py](main.py)
- Graph wiring: [Graph/graph.py](Graph/graph.py)
- Agent prompt: [Graph/prompt.py](Graph/prompt.py)
- Tools: [Graph/Nodes/read_estate_tools.py](Graph/Nodes/read_estate_tools.py)
- Model node: [Graph/Nodes/model.py](Graph/Nodes/model.py)
- Embedding node: [Graph/Nodes/document_embedding.py](Graph/Nodes/document_embedding.py)
- App configuration and clients: [App/app.py](App/app.py)
- Env config loader: [Constants/config.py](Constants/config.py)
- Listings data: [knowledge_v2/06_property_listings.json](knowledge_v2/06_property_listings.json)

Requirements
------------
- Python 3.10+
- Azure OpenAI credentials
- Pinecone credentials

Environment Variables
---------------------
Set these in your shell or a .env file:

- AZURE_OPENAI_ENDPOINT
- AZURE_OPENAI_KEY
- AZURE_OPENAI_API_VERSION
- AZURE_GPT41_DEPLOYMENT
- AZURE_GPT41_MINI_DEPLOYMENT
- PINECONE_API_KEY
- PINECONE_INDEX_NAME
- PINECONE_NAMESPACE
- PINECONE_EMBEDDING_MODEL

Install
-------
1) Create and activate a virtual environment.
2) Install dependencies from [requirements.txt](requirements.txt).

Run
---
Start the interactive chat loop:

python main.py

Notes
-----
- The graph embeds knowledge PDFs listed in [Graph/Nodes/document_embedding.py](Graph/Nodes/document_embedding.py). Ensure those files exist in the knowledge directory before running.
- Listings are read from [knowledge_v2/06_property_listings.json](knowledge_v2/06_property_listings.json).
- A SQLite checkpoint database is created at langgraph-agent/agent_state.db.
- The listing tool prompts for confirmation before filtering data; respond with "continue" when asked.
