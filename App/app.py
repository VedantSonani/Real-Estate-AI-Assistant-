from langgraph.checkpoint.sqlite import SqliteSaver
from langchain_openai import AzureChatOpenAI
from langchain_pinecone import PineconeVectorStore, PineconeEmbeddings
from pinecone import Pinecone
import sqlite3

from Constants.config import Settings


class App:
    # SQLite saver for the graph state
    conn = sqlite3.connect("langgraph-agent/agent_state.db", check_same_thread=False)
    sqlite_saver = SqliteSaver(conn=conn)

    gpt41_mini = AzureChatOpenAI(
                    azure_endpoint      = Settings.AzureOpenAIConfig.AZURE_OPENAI_ENDPOINT,
                    azure_deployment    = Settings.AzureOpenAIConfig.AZURE_GPT41_MINI_DEPLOYMENT,
                    api_key             = Settings.AzureOpenAIConfig.AZURE_OPENAI_KEY,
                    api_version         = Settings.AzureOpenAIConfig.AZURE_OPENAI_API_VERSION,
                    temperature         = 0
                )

    pinecone        = Pinecone(api_key=Settings.PineconeConfig.PINECONE_API_KEY)
    embedding_model = PineconeEmbeddings(model=Settings.PineconeConfig.PINECONE_EMBEDDING_MODEL, api_key=Settings.PineconeConfig.PINECONE_API_KEY)
    pinecone_index  = pinecone.Index(Settings.PineconeConfig.PINECONE_INDEX_NAME)
    
    vector_store    = PineconeVectorStore(
                        index        = pinecone_index, 
                        embedding    = embedding_model, 
                        namespace    = Settings.PineconeConfig.PINECONE_NAMESPACE
                    )