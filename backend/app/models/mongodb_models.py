# backend/app/models/mongodb_models.py
from typing import Optional, List, Any, Dict
from datetime import datetime
from pydantic import BaseModel, Field, EmailStr
from bson import ObjectId
from pydantic.json_schema import JsonSchemaValue

class PyObjectId(ObjectId):
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        from pydantic_core import core_schema
        return core_schema.union_schema([
            core_schema.is_instance_schema(ObjectId),
            core_schema.no_info_plain_validator_function(cls.validate),
        ])

    @classmethod
    def validate(cls, v):
        if isinstance(v, ObjectId):
            return v
        if isinstance(v, str):
            if not ObjectId.is_valid(v):
                raise ValueError("Invalid ObjectId")
            return ObjectId(v)
        raise ValueError("Invalid ObjectId")

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema: JsonSchemaValue) -> None:
        field_schema.update(type="string")

# ===== ENHANCED USER MODEL WITH MLOPS FEATURES =====
class User(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    email: EmailStr = Field(...)
    name: str = Field(...)
    password: str = Field(...)
    current_plan: str = Field(default="free")
    queries_used: int = Field(default=0)
    fine_tune_jobs: int = Field(default=0)
    datasets_count: int = Field(default=0)
    billing_cycle: Optional[str] = None
    
    # MLOps specific fields
    mlflow_experiment_id: Optional[str] = None
    feature_store_online: bool = Field(default=False)
    model_deployment_quota: int = Field(default=5)
    api_rate_limit: int = Field(default=100)
    
    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# ===== ENHANCED DATASET MODEL WITH QUALITY METRICS =====
class Dataset(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    user_id: PyObjectId = Field(...)
    name: str = Field(...)
    file_name: str = Field(...)
    row_count: int = Field(...)
    column_count: int = Field(...)
    file_size: int = Field(...)
    status: str = Field(default="processing")
    preview_data: Optional[Any] = None
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Enhanced dataset fields
    data_quality_score: Optional[float] = None
    data_quality_report: Optional[Dict[str, Any]] = None
    feature_columns: Optional[List[str]] = None
    target_column: Optional[str] = None
    data_types: Optional[Dict[str, str]] = None
    missing_values: Optional[Dict[str, int]] = None
    statistical_summary: Optional[Dict[str, Any]] = None
    
    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# ===== ENHANCED MODEL WITH MLFLOW INTEGRATION =====
class Model(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    user_id: PyObjectId = Field(...)
    name: str = Field(...)
    base_model: str = Field(...)
    version: str = Field(...)
    accuracy: Optional[str] = None
    f1_score: Optional[str] = None
    loss: Optional[str] = None
    status: str = Field(default="ready")
    dataset_id: Optional[PyObjectId] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Enhanced model fields
    mlflow_run_id: Optional[str] = None
    model_artifact_path: Optional[str] = None
    model_signature: Optional[Dict[str, Any]] = None
    input_schema: Optional[Dict[str, Any]] = None
    output_schema: Optional[Dict[str, Any]] = None
    hyperparameters: Optional[Dict[str, Any]] = None
    training_metrics: Optional[Dict[str, Any]] = None
    model_size_mb: Optional[float] = None
    inference_time_ms: Optional[float] = None
    deployment_status: str = Field(default="not_deployed")
    deployment_endpoint: Optional[str] = None
    
    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# ===== ENHANCED FINE-TUNING WITH ADVANCED MONITORING =====
class FineTuneJob(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    user_id: PyObjectId = Field(...)
    model_id: Optional[PyObjectId] = None
    dataset_id: PyObjectId = Field(...)
    base_model: str = Field(...)
    status: str = Field(default="preparing")
    progress: int = Field(default=0)
    current_step: Optional[str] = None
    logs: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    
    # Enhanced fine-tuning fields
    training_config: Optional[Dict[str, Any]] = None
    resource_allocation: Optional[Dict[str, Any]] = None
    gpu_type: Optional[str] = None
    gpu_count: int = Field(default=1)
    memory_usage_gb: Optional[float] = None
    training_time_hours: Optional[float] = None
    validation_metrics: Optional[Dict[str, Any]] = None
    test_metrics: Optional[Dict[str, Any]] = None
    checkpoint_path: Optional[str] = None
    tensorboard_logs: Optional[str] = None
    
    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# ===== MODEL MONITORING AND DRIFT DETECTION =====
class ModelMonitoring(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    model_id: PyObjectId = Field(...)
    user_id: PyObjectId = Field(...)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Performance metrics
    prediction_count: int = Field(default=0)
    average_latency_ms: Optional[float] = None
    error_rate: Optional[float] = None
    
    # Drift detection
    data_drift_score: Optional[float] = None
    data_drift_detected: bool = Field(default=False)
    concept_drift_score: Optional[float] = None
    concept_drift_detected: bool = Field(default=False)
    
    # Feature statistics
    feature_statistics: Optional[Dict[str, Any]] = None
    prediction_distribution: Optional[Dict[str, Any]] = None
    
    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# ===== FEATURE STORE MODEL =====
class FeatureStore(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    user_id: PyObjectId = Field(...)
    name: str = Field(...)
    description: Optional[str] = None
    feature_definitions: List[Dict[str, Any]] = Field(...)
    online_store_config: Optional[Dict[str, Any]] = None
    offline_store_config: Optional[Dict[str, Any]] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}