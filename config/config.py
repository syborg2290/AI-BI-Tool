import os
from dotenv import load_dotenv

# Load environment-specific file
# env_file = ".env.production" if os.getenv("APP_ENV") == "production" else ".env"
env_file = ".env"
load_dotenv(env_file)

class Config:
    APP_ENV = os.getenv("APP_ENV", "development")
    APP_HOST = os.getenv("APP_HOST", "127.0.0.1")
    APP_PORT = int(os.getenv("APP_PORT", 9001))
    ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "DEBUG")
    ENABLE_SWAGGER = APP_ENV == "development"  # Disable Swagger in production
    BASE_URL = f"http://{APP_HOST}:{APP_PORT}"
    CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")
    CHROMA_ALLOW_RESET = os.getenv("CHROMA_ALLOW_RESET", "True").lower() == "true"

     # LLM configuration
    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")

    AGENT_EMBEDDER_PROVIDER = os.getenv("AGENT_EMBEDDER_PROVIDER", "")
    AGENT_EMBEDDER_MODEL = os.getenv("AGENT_EMBEDDER_MODEL", "")
    

config = Config()    