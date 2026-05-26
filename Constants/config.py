from dotenv import load_dotenv
import os
load_dotenv()

class Settings:    
    class AzureOpenAIConfig:
        AZURE_OPENAI_ENDPOINT       = os.getenv("AZURE_OPENAI_ENDPOINT")
        AZURE_OPENAI_KEY            = os.getenv("AZURE_OPENAI_KEY")
        AZURE_OPENAI_API_VERSION    = os.getenv("AZURE_OPENAI_API_VERSION")
        AZURE_GPT41_DEPLOYMENT      = os.getenv("AZURE_GPT41_DEPLOYMENT")
        AZURE_GPT41_MINI_DEPLOYMENT = os.getenv("AZURE_GPT41_MINI_DEPLOYMENT")
    
    class PineconeConfig:
        PINECONE_API_KEY            = os.getenv("PINECONE_API_KEY")
        PINECONE_INDEX_NAME         = os.getenv("PINECONE_INDEX_NAME")
        PINECONE_NAMESPACE          = os.getenv("PINECONE_NAMESPACE")
        PINECONE_EMBEDDING_MODEL    = os.getenv("PINECONE_EMBEDDING_MODEL")