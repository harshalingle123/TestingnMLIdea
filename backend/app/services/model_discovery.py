# backend/app/services/model_discovery.py
import aiohttp
import asyncio
from typing import List, Dict, Any, Optional
from huggingface_hub import HfApi, ModelFilter
import torch
import tensorflow as tf
import tensorflow_hub as hub
from app.core.config import settings
from app.core.logging import logger

class ModelDiscoveryService:
    def __init__(self):
        self.hf_api = HfApi()
        
    async def search_huggingface_models(self, query: str, task: Optional[str] = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Search Hugging Face models"""
        try:
            filter_params = ModelFilter(
                search=query,
                task=task
            )
            
            models = self.hf_api.list_models(
                filter=filter_params,
                limit=limit,
                sort="downloads",
                direction=-1
            )
            
            results = []
            for model in models:
                results.append({
                    "id": model.id,
                    "name": model.id.split("/")[-1],
                    "author": model.id.split("/")[0] if "/" in model.id else "unknown",
                    "description": getattr(model, 'card_data', {}).get('description', 'No description'),
                    "downloads": getattr(model, 'downloads', 0),
                    "likes": getattr(model, 'likes', 0),
                    "tags": getattr(model, 'tags', []),
                    "task": getattr(model, 'pipeline_tag', 'unknown'),
                    "source": "huggingface",
                    "url": f"https://huggingface.co/{model.id}",
                    "private": getattr(model, 'private', False)
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Hugging Face model search failed: {e}")
            return []

    async def search_tensorflow_hub_models(self, query: str) -> List[Dict[str, Any]]:
        """Search TensorFlow Hub models"""
        try:
            # TensorFlow Hub doesn't have a direct API, so we use their search interface
            url = "https://tfhub.dev/api/search"
            params = {"q": query, "limit": 10}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        results = []
                        for item in data.get("results", []):
                            results.append({
                                "id": item.get("name", ""),
                                "name": item.get("title", ""),
                                "description": item.get("description", ""),
                                "publisher": item.get("publisher", {}).get("name", "Unknown"),
                                "tags": item.get("tags", []),
                                "source": "tensorflow_hub",
                                "url": f"https://tfhub.dev/{item.get('name', '')}",
                                "format": item.get("format", "unknown")
                            })
                        return results
            
            return []
            
        except Exception as e:
            logger.error(f"TensorFlow Hub model search failed: {e}")
            return []

    async def search_pytorch_hub_models(self, query: str) -> List[Dict[str, Any]]:
        """Search PyTorch Hub models"""
        try:
            # PyTorch Hub models
            pytorch_models = [
                {
                    "id": "resnet18",
                    "name": "ResNet-18",
                    "description": "ResNet-18 pre-trained on ImageNet",
                    "source": "pytorch_hub",
                    "url": "https://pytorch.org/hub/pytorch_vision_resnet/",
                    "task": "image-classification"
                },
                {
                    "id": "resnet50",
                    "name": "ResNet-50",
                    "description": "ResNet-50 pre-trained on ImageNet",
                    "source": "pytorch_hub",
                    "url": "https://pytorch.org/hub/pytorch_vision_resnet/",
                    "task": "image-classification"
                },
                {
                    "id": "bert-base-uncased",
                    "name": "BERT Base Uncased",
                    "description": "BERT model pre-trained on English text",
                    "source": "pytorch_hub",
                    "url": "https://pytorch.org/hub/huggingface_pytorch-transformers/",
                    "task": "text-classification"
                }
            ]
            
            # Filter based on query
            return [model for model in pytorch_models if query.lower() in model['name'].lower() or query.lower() in model['description'].lower()]
            
        except Exception as e:
            logger.error(f"PyTorch Hub model search failed: {e}")
            return []

    async def search_openmmlab_models(self, query: str) -> List[Dict[str, Any]]:
        """Search OpenMMLab models"""
        try:
            openmmlab_models = [
                {
                    "id": "faster-rcnn",
                    "name": "Faster R-CNN",
                    "description": "Object detection model from MMDetection",
                    "source": "openmmlab",
                    "url": "https://github.com/open-mmlab/mmdetection",
                    "task": "object-detection"
                },
                {
                    "id": "mask-rcnn",
                    "name": "Mask R-CNN",
                    "description": "Instance segmentation model from MMDetection",
                    "source": "openmmlab",
                    "url": "https://github.com/open-mmlab/mmdetection",
                    "task": "instance-segmentation"
                },
                {
                    "id": "deeplabv3",
                    "name": "DeepLabV3",
                    "description": "Semantic segmentation model from MMSegmentation",
                    "source": "openmmlab",
                    "url": "https://github.com/open-mmlab/mmsegmentation",
                    "task": "semantic-segmentation"
                }
            ]
            
            return [model for model in openmmlab_models if query.lower() in model['name'].lower() or query.lower() in model['description'].lower()]
            
        except Exception as e:
            logger.error(f"OpenMMLab model search failed: {e}")
            return []

    async def search_comprehensive_models(self, query: str, task: Optional[str] = None, sources: List[str] = None) -> Dict[str, List[Dict[str, Any]]]:
        """Search across multiple model sources"""
        if sources is None:
            sources = ["huggingface", "tensorflow_hub", "pytorch_hub", "openmmlab"]
        
        tasks = []
        
        if "huggingface" in sources:
            tasks.append(self.search_huggingface_models(query, task))
        if "tensorflow_hub" in sources:
            tasks.append(self.search_tensorflow_hub_models(query))
        if "pytorch_hub" in sources:
            tasks.append(self.search_pytorch_hub_models(query))
        if "openmmlab" in sources:
            tasks.append(self.search_openmmlab_models(query))
        
        results = await asyncio.gather(*tasks)
        
        return {
            "huggingface": results[0] if "huggingface" in sources else [],
            "tensorflow_hub": results[1] if "tensorflow_hub" in sources else [],
            "pytorch_hub": results[2] if "pytorch_hub" in sources else [],
            "openmmlab": results[3] if "openmmlab" in sources else [],
            "query": query,
            "task": task,
            "total_results": sum(len(result) for result in results)
        }

    async def get_model_info(self, source: str, model_id: str) -> Dict[str, Any]:
        """Get detailed model information"""
        try:
            if source == "huggingface":
                model_info = self.hf_api.model_info(model_id)
                return {
                    "id": model_info.id,
                    "sha": model_info.sha,
                    "tags": model_info.tags,
                    "pipeline_tag": model_info.pipeline_tag,
                    "siblings": [sibling.rfilename for sibling in model_info.siblings],
                    "config": model_info.card_data if model_info.card_data else {},
                    "downloads": model_info.downloads,
                    "likes": model_info.likes,
                    "created_at": model_info.created_at,
                    "last_modified": model_info.last_modified
                }
            
            return {"error": "Detailed info not available for this source"}
            
        except Exception as e:
            logger.error(f"Model info retrieval failed: {e}")
            return {"error": str(e)}

    async def load_model_preview(self, source: str, model_id: str):
        """Load a model for preview/testing"""
        try:
            if source == "huggingface":
                from transformers import AutoTokenizer, AutoModel
                import torch
                
                # Load tokenizer and model
                tokenizer = AutoTokenizer.from_pretrained(model_id)
                model = AutoModel.from_pretrained(model_id)
                
                # Test inference
                inputs = tokenizer("Hello, this is a test.", return_tensors="pt")
                with torch.no_grad():
                    outputs = model(**inputs)
                
                return {
                    "model_loaded": True,
                    "tokenizer_vocab_size": len(tokenizer),
                    "model_parameters": sum(p.numel() for p in model.parameters()),
                    "test_output_shape": outputs.last_hidden_state.shape
                }
            
            return {"error": "Model preview not available for this source"}
            
        except Exception as e:
            logger.error(f"Model preview failed: {e}")
            return {"error": str(e)}