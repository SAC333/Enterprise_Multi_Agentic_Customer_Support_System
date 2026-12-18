from pydantic import AliasChoices, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = ""
    server_address: str = ""

    pinecone_api_key: str = ""
    pinecone_index: str = "enterprise-multi-agent"
    pinecone_cloud: str = "aws"
    pinecone_region: str = "us-east-1"

    openai_api_key: str = ""

    embedding_model: str = Field(
        default="BAAI/bge-large-en-v1.5",
        validation_alias=AliasChoices("EMBEDDING_MODEL", "LOCAL_EMBEDDING_MODEL"),
    )
    embedding_dimensions: int = Field(
        default=1024,
        validation_alias=AliasChoices("EMBEDDING_DIMENSIONS", "EMBEDDING_DIM"),
    )

    groq_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("GROQ_API_KEY", "GROK_API_KEY"),
    )
    groq_base_url: str = Field(
        default="https://api.groq.com/openai/v1",
        validation_alias=AliasChoices("GROQ_BASE_URL", "GROK_BASE_URL"),
    )
    groq_chat_model: str = Field(
        default="openai/gpt-oss-120b",
        validation_alias=AliasChoices("GROQ_CHAT_MODEL", "GROK_CHAT_MODEL"),
    )
    groq_embedding_model: str = Field(
        default="Qwen3-Embedding-0.6B",
        validation_alias=AliasChoices("GROQ_EMBEDDING_MODEL", "GROK_EMBEDDING_MODEL"),
    )
    groq_embedding_model_new: str = Field(
        default="openai/text-embedding-3-small",
        validation_alias=AliasChoices(
            "GROQ_EMBEDDING_MODEL_NEW",
            "GROK_EMBEDDING_MODEL_NEW",
        ),
    )

    rius_api_key: str = ""
    rius_service_name: str = "enterprise-multi-agent"
    rius_capture_content: bool = False

    enable_nemo: bool = True
    nemoguardrails_llm_framework: str = Field(
        default="langchain",
        validation_alias=AliasChoices(
            "NEMOGUARDRAILS_LLM_FRAMEWORK",
            "NEMOGAURDRAILS_LLM_FRAMEWORK",
        ),
    )

    @field_validator("database_url", mode="after")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        if not value:
            return value
        return value.replace("sslmodel=", "sslmode=")

    @field_validator("groq_base_url", mode="after")
    @classmethod
    def normalize_groq_base_url(cls, value: str) -> str:
        if "api.grok.com" in value:
            return "https://api.groq.com/openai/v1"
        return value.rstrip("/")


settings = Settings()