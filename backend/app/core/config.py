# backend/app/core/config.py
from pydantic_settings import BaseSettings
from typing import List, Optional, Dict, Any
import secrets

class Settings(BaseSettings):
    # Core Settings
    MONGO_URI: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"
    ENVIRONMENT: str = "development"
    
    # Google OAuth
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    GOOGLE_REDIRECT_URI: Optional[str] = None
    
    # ===== ENHANCED MLOPS SETTINGS =====
    
    # Claude AI Integration
    ANTHROPIC_API_KEY: Optional[str] = None
    CLAUDE_MODEL: str = "claude-3-sonnet-20240229"
    CLAUDE_MAX_TOKENS: int = 4096
    CLAUDE_TEMPERATURE: float = 0.7
    
    # OpenAI Integration
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    
    # MLflow Configuration
    MLFLOW_TRACKING_URI: str = "sqlite:///mlflow.db"
    MLFLOW_ARTIFACT_LOCATION: str = "./mlflow_artifacts"
    MLFLOW_EXPERIMENT_NAME: str = "smart_ml_assistant"
    
    # Feature Store
    FEATURE_STORE_CONFIG_PATH: str = "./feature_store.yaml"
    
    # Model Registry
    MODEL_REGISTRY_PATH: str = "./model_registry"
    MODEL_CACHE_TTL: int = 3600  # 1 hour
    
    # Redis Configuration
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # Cloud Storage
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: Optional[str] = None
    
    AZURE_STORAGE_CONNECTION_STRING: Optional[str] = None
    AZURE_CONTAINER_NAME: Optional[str] = None
    
    GCP_PROJECT_ID: Optional[str] = None
    GCP_STORAGE_BUCKET: Optional[str] = None
    
    # Monitoring & Alerting
    PROMETHEUS_PORT: int = 8001
    GRAFANA_URL: Optional[str] = None
    GRAFANA_API_KEY: Optional[str] = None
    
    # Model Monitoring
    DRIFT_DETECTION_THRESHOLD: float = 0.1
    PERFORMANCE_MONITORING_INTERVAL: int = 300  # 5 minutes
    
    # Distributed Computing
    RAY_HEAD_NODE: str = "localhost:6379"
    DASK_SCHEDULER_ADDRESS: str = "localhost:8786"
    
    # Security
    ENCRYPT_DATA_AT_REST: bool = True
    MODEL_SIGNING_KEY: Optional[str] = None
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_BURST: int = 10
    
    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    def generate_model_signing_key(self) -> str:
        if not self.MODEL_SIGNING_KEY:
            self.MODEL_SIGNING_KEY = secrets.token_urlsafe(32)
        return self.MODEL_SIGNING_KEY
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()