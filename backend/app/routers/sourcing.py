# backend/app/routers/sourcing.py
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Dict, Any, Optional
from app.services.dataset_discovery import dataset_discovery_service
from app.services.model_discovery import model_discovery_service
from app.mongodb import mongodb
from app.models.mongodb_models import User
from app.dependencies import get_current_user

router = APIRouter(prefix="/api/sourcing", tags=["Sourcing"])

# ===== DATASET SOURCING =====
@router.get("/datasets/search")
async def search_datasets(
    query: str,
    sources: Optional[str] = "huggingface,kaggle,tensorflow,azure",
    limit: int = 10,
    current_user: User = Depends(get_current_user),
):
    """Search for datasets across multiple sources"""
    try:
        source_list = sources.split(",") if sources else ["huggingface"]
        
        results = await dataset_discovery_service.search_comprehensive_datasets(
            query=query,
            sources=source_list
        )
        
        return {
            "results": results,
            "query": query,
            "sources": source_list,
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Dataset search failed: {str(e)}"
        )

@router.get("/datasets/preview/{source}/{dataset_id}")
async def preview_dataset(
    source: str,
    dataset_id: str,
    current_user: User = Depends(get_current_user),
):
    """Preview a dataset"""
    try:
        preview = await dataset_discovery_service.preview_dataset(
            source=source,
            dataset_id=dataset_id
        )
        
        return {
            "preview": preview,
            "source": source,
            "dataset_id": dataset_id,
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Dataset preview failed: {str(e)}"
        )

@router.post("/datasets/import/{source}/{dataset_id}")
async def import_dataset(
    source: str,
    dataset_id: str,
    name: Optional[str] = None,
    current_user: User = Depends(get_current_user),
):
    """Import a dataset from external source"""
    try:
        # Implementation for importing dataset
        # This would download the dataset and store it in your system
        import_result = await dataset_discovery_service.import_dataset(
            source=source,
            dataset_id=dataset_id,
            user_id=str(current_user.id),
            name=name
        )
        
        return {
            "import_result": import_result,
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Dataset import failed: {str(e)}"
        )

# ===== MODEL SOURCING =====
@router.get("/models/search")
async def search_models(
    query: str,
    task: Optional[str] = None,
    sources: Optional[str] = "huggingface,tensorflow_hub,pytorch_hub,openmmlab",
    limit: int = 10,
    current_user: User = Depends(get_current_user),
):
    """Search for models across multiple sources"""
    try:
        source_list = sources.split(",") if sources else ["huggingface"]
        
        results = await model_discovery_service.search_comprehensive_models(
            query=query,
            task=task,
            sources=source_list
        )
        
        return {
            "results": results,
            "query": query,
            "task": task,
            "sources": source_list,
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model search failed: {str(e)}"
        )

@router.get("/models/info/{source}/{model_id}")
async def get_model_info(
    source: str,
    model_id: str,
    current_user: User = Depends(get_current_user),
):
    """Get detailed model information"""
    try:
        model_info = await model_discovery_service.get_model_info(
            source=source,
            model_id=model_id
        )
        
        return {
            "model_info": model_info,
            "source": source,
            "model_id": model_id,
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model info retrieval failed: {str(e)}"
        )

@router.post("/models/preview/{source}/{model_id}")
async def preview_model(
    source: str,
    model_id: str,
    current_user: User = Depends(get_current_user),
):
    """Preview/load a model for testing"""
    try:
        preview = await model_discovery_service.load_model_preview(
            source=source,
            model_id=model_id
        )
        
        return {
            "preview": preview,
            "source": source,
            "model_id": model_id,
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model preview failed: {str(e)}"
        )

@router.post("/models/import/{source}/{model_id}")
async def import_model(
    source: str,
    model_id: str,
    name: Optional[str] = None,
    current_user: User = Depends(get_current_user),
):
    """Import a model from external source"""
    try:
        # Implementation for importing model
        import_result = await model_discovery_service.import_model(
            source=source,
            model_id=model_id,
            user_id=str(current_user.id),
            name=name
        )
        
        return {
            "import_result": import_result,
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model import failed: {str(e)}"
        )

# ===== RECOMMENDATIONS =====
@router.get("/recommendations/datasets")
async def get_dataset_recommendations(
    task_type: str,
    current_user: User = Depends(get_current_user),
):
    """Get dataset recommendations based on task type"""
    try:
        recommendations = await dataset_discovery_service.get_recommendations(
            task_type=task_type,
            user_id=str(current_user.id)
        )
        
        return {
            "recommendations": recommendations,
            "task_type": task_type,
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Dataset recommendations failed: {str(e)}"
        )

@router.get("/recommendations/models")
async def get_model_recommendations(
    task_type: str,
    dataset_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
):
    """Get model recommendations based on task type and dataset"""
    try:
        recommendations = await model_discovery_service.get_recommendations(
            task_type=task_type,
            dataset_id=dataset_id,
            user_id=str(current_user.id)
        )
        
        return {
            "recommendations": recommendations,
            "task_type": task_type,
            "dataset_id": dataset_id,
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model recommendations failed: {str(e)}"
        )