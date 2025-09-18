from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    aws_region: str = "us-east-1"
    aws_profile: Optional[str] = None

    bedrock_model_id: str = "anthropic.claude-v2"
    dynamodb_table: str = "policies"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
