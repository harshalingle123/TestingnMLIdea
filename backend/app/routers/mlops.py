# backend/app/routers/mlops.py
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from typing import List, Dict, Any, Optional
from app.services.claude_service import claude_service
from app.services.mlflow_service import mlflow_service
from app.services.deployment_service import deployment_service
from app.services.monitoring_service import monitoring_service
from app.mongodb import mongodb
from app.models.mongodb_models import User, Dataset, Model
from app.dependencies import get_current_user
from bson import ObjectId
from datetime import datetime
import json

router = APIRouter(prefix="/api/mlops", tags=["MLOps"])

# ===== CLAUDE AI INTEGRATION =====
@router.post("/claude/analyze-dataset/{dataset_id}")
async def analyze_dataset_with_claude(
    dataset_id: str,
    current_user: User = Depends(get_current_user),
):
    """Analyze dataset using Claude AI"""
    try:
        dataset = await mongodb.database["datasets"].find_one(
            {"_id": ObjectId(dataset_id), "user_id": current_user.id}
        )
        
        if not dataset:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Dataset not found"
            )
        
        analysis = await claude_service.analyze_dataset(dataset)
        return {"analysis": analysis, "status": "success"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Claude analysis failed: {str(e)}"
        )

@router.post("/claude/suggest-architecture")
async def suggest_model_architecture(
    task_type: str,
    dataset_id: str,
    current_user: User = Depends(get_current_user),
):
    """Get model architecture suggestions from Claude"""
    try:
        dataset = await mongodb.database["datasets"].find_one(
            {"_id": ObjectId(dataset_id), "user_id": current_user.id}
        )
        
        if not dataset:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Dataset not found"
            )
        
        suggestions = await claude_service.suggest_model_architecture(
            task_type, dataset
        )
        return {"suggestions": suggestions, "status": "success"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Architecture suggestion failed: {str(e)}"
        )

@router.post("/claude/explain-performance/{model_id}")
async def explain_model_performance(
    model_id: str,
    current_user: User = Depends(get_current_user),
):
    """Get explanation of model performance from Claude"""
    try:
        model = await mongodb.database["models"].find_one(
            {"_id": ObjectId(model_id), "user_id": current_user.id}
        )
        
        if not model:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Model not found"
            )
        
        explanation = await claude_service.explain_model_performance(
            model.get("training_metrics", {})
        )
        return {"explanation": explanation, "status": "success"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Performance explanation failed: {str(e)}"
        )

# ===== MLFLOW INTEGRATION =====
@router.post("/mlflow/start-run/{model_name}")
async def start_mlflow_run(
    model_name: str,
    tags: Optional[Dict[str, Any]] = None,
    current_user: User = Depends(get_current_user),
):
    """Start a new MLflow run"""
    try:
        run_id = mlflow_service.start_run(
            str(current_user.id), 
            model_name, 
            tags
        )
        return {"run_id": run_id, "status": "success"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start MLflow run: {str(e)}"
        )

@router.post("/mlflow/log-metrics/{run_id}")
async def log_mlflow_metrics(
    run_id: str,
    metrics: Dict[str, float],
    step: Optional[int] = None,
    current_user: User = Depends(get_current_user),
):
    """Log metrics to MLflow run"""
    try:
        mlflow_service.log_metrics(metrics, step)
        return {"status": "success", "message": "Metrics logged successfully"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to log metrics: {str(e)}"
        )

@router.post("/mlflow/register-model/{run_id}")
async def register_mlflow_model(
    run_id: str,
    model_name: str,
    model_path: str,
    tags: Optional[Dict[str, str]] = None,
    current_user: User = Depends(get_current_user),
):
    """Register model in MLflow Model Registry"""
    try:
        model_version = mlflow_service.register_model(
            model_name, run_id, model_path, tags
        )
        return {
            "model_name": model_name,
            "version": model_version.version,
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to register model: {str(e)}"
        )

# ===== MODEL DEPLOYMENT =====
@router.post("/deploy/{model_name}/{model_version}")
async def deploy_model(
    model_name: str,
    model_version: str,
    deployment_config: Dict[str, Any],
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
):
    """Deploy a model"""
    try:
        # Start deployment in background
        background_tasks.add_task(
            deployment_service.deploy_model,
            model_path=f"./models/{model_name}/{model_version}",
            model_name=model_name,
            model_version=model_version,
            deployment_config=deployment_config
        )
        
        return {
            "status": "deployment_started",
            "message": "Model deployment started in background",
            "model_name": model_name,
            "model_version": model_version
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start model deployment: {str(e)}"
        )

@router.post("/predict/{model_name}/{model_version}")
async def model_prediction(
    model_name: str,
    model_version: str,
    input_data: Dict[str, Any],
    current_user: User = Depends(get_current_user),
):
    """Make prediction using deployed model"""
    try:
        prediction = await deployment_service.predict(
            model_name, model_version, input_data
        )
        return prediction
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )

@router.delete("/undeploy/{model_name}/{model_version}")
async def undeploy_model(
    model_name: str,
    model_version: str,
    current_user: User = Depends(get_current_user),
):
    """Undeploy a model"""
    try:
        result = await deployment_service.undeploy_model(
            model_name, model_version
        )
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to undeploy model: {str(e)}"
        )

@router.get("/deployments")
async def list_deployments(
    current_user: User = Depends(get_current_user),
):
    """List all model deployments"""
    try:
        deployments = deployment_service.list_deployments()
        return {"deployments": deployments, "status": "success"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list deployments: {str(e)}"
        )

# ===== MODEL MONITORING =====
@router.get("/monitor/{model_id}/metrics")
async def get_model_metrics(
    model_id: str,
    time_range: str = "24h",
    current_user: User = Depends(get_current_user),
):
    """Get model monitoring metrics"""
    try:
        metrics = await monitoring_service.get_model_metrics(
            model_id, time_range
        )
        return {"metrics": metrics, "status": "success"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get model metrics: {str(e)}"
        )

@router.get("/monitor/{model_id}/drift")
async def detect_model_drift(
    model_id: str,
    current_user: User = Depends(get_current_user),
):
    """Detect model drift"""
    try:
        drift_info = await monitoring_service.detect_drift(model_id)
        return {"drift": drift_info, "status": "success"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to detect drift: {str(e)}"
        )

@router.post("/monitor/{model_id}/analyze-drift")
async def analyze_drift_with_claude(
    model_id: str,
    current_user: User = Depends(get_current_user),
):
    """Analyze model drift using Claude AI"""
    try:
        # Get current and baseline statistics
        current_stats = await monitoring_service.get_current_statistics(model_id)
        baseline_stats = await monitoring_service.get_baseline_statistics(model_id)
        
        # Analyze with Claude
        analysis = await claude_service.monitor_model_drift(
            current_stats, baseline_stats
        )
        
        return {"analysis": analysis, "status": "success"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Drift analysis failed: {str(e)}"
        )