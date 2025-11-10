# backend/app/services/deployment_service.py
import bentoml
import ray
from ray import serve
from typing import Dict, Any, Optional, List
import asyncio
import os
from datetime import datetime
from app.core.config import settings
from app.core.logging import logger

class ModelDeploymentService:
    def __init__(self):
        self.deployment_platform = "bentoml"  # or "ray_serve"
        self.models = {}  # In-memory model registry

    async def deploy_model(self, model_path: str, model_name: str, 
                          model_version: str, deployment_config: Dict[str, Any]) -> Dict[str, Any]:
        """Deploy a model using BentoML or Ray Serve"""
        try:
            if self.deployment_platform == "bentoml":
                return await self._deploy_with_bentoml(model_path, model_name, model_version, deployment_config)
            elif self.deployment_platform == "ray_serve":
                return await self._deploy_with_ray_serve(model_path, model_name, model_version, deployment_config)
            else:
                raise ValueError(f"Unsupported deployment platform: {self.deployment_platform}")
                
        except Exception as e:
            logger.error(f"Model deployment failed: {e}")
            return {"status": "failed", "error": str(e)}

    async def _deploy_with_bentoml(self, model_path: str, model_name: str, 
                                 model_version: str, deployment_config: Dict[str, Any]) -> Dict[str, Any]:
        """Deploy model using BentoML"""
        try:
            # Create BentoML service
            service_name = f"{model_name}_{model_version}".replace(".", "_")
            
            # Build BentoML service
            bentoml_service = self._create_bentoml_service(model_path, model_name, deployment_config)
            
            # Save model to BentoML
            bento_model = bentoml.sklearn.save_model(
                service_name,
                bentoml_service,
                labels={
                    "model_name": model_name,
                    "model_version": model_version,
                    "created_at": datetime.now().isoformat()
                }
            )
            
            # Build Bento
            bento = bentoml.bentos.build(
                service=bentoml_service,
                name=service_name,
                version=model_version,
                labels={
                    "model_name": model_name,
                    "deployment_platform": "bentoml"
                }
            )
            
            # Deploy Bento
            deployment = bentoml.deployment.create(
                name=service_name,
                bento=bento,
                config=deployment_config
            )
            
            deployment_info = {
                "deployment_id": deployment.id,
                "service_name": service_name,
                "endpoint": deployment.endpoint,
                "status": "deployed",
                "platform": "bentoml",
                "created_at": datetime.now().isoformat()
            }
            
            # Store deployment info
            self.models[service_name] = deployment_info
            
            logger.info(f"Model deployed successfully with BentoML: {service_name}")
            return deployment_info
            
        except Exception as e:
            logger.error(f"BentoML deployment failed: {e}")
            return {"status": "failed", "error": str(e)}

    async def _deploy_with_ray_serve(self, model_path: str, model_name: str, 
                                   model_version: str, deployment_config: Dict[str, Any]) -> Dict[str, Any]:
        """Deploy model using Ray Serve"""
        try:
            # Initialize Ray
            if not ray.is_initialized():
                ray.init(address=settings.RAY_HEAD_NODE)
            
            # Create Ray Serve deployment
            service_name = f"{model_name}_{model_version}".replace(".", "_")
            
            @serve.deployment(
                name=service_name,
                num_replicas=deployment_config.get("num_replicas", 1),
                ray_actor_options={"num_cpus": deployment_config.get("num_cpus", 1)}
            )
            class ModelDeployment:
                def __init__(self, model_path: str):
                    self.model = self._load_model(model_path)
                
                def _load_model(self, model_path: str):
                    # Load model based on type
                    if model_path.endswith('.pkl'):
                        import joblib
                        return joblib.load(model_path)
                    elif model_path.endswith('.pt'):
                        import torch
                        return torch.load(model_path)
                    else:
                        raise ValueError(f"Unsupported model format: {model_path}")
                
                async def __call__(self, request):
                    data = await request.json()
                    prediction = self.model.predict(data["input"])
                    return {"prediction": prediction.tolist()}
            
            # Deploy the model
            deployment = serve.run(ModelDeployment.bind(model_path))
            
            deployment_info = {
                "deployment_id": service_name,
                "service_name": service_name,
                "endpoint": f"http://localhost:8000/{service_name}",
                "status": "deployed",
                "platform": "ray_serve",
                "created_at": datetime.now().isoformat()
            }
            
            # Store deployment info
            self.models[service_name] = deployment_info
            
            logger.info(f"Model deployed successfully with Ray Serve: {service_name}")
            return deployment_info
            
        except Exception as e:
            logger.error(f"Ray Serve deployment failed: {e}")
            return {"status": "failed", "error": str(e)}

    async def predict(self, model_name: str, model_version: str, 
                     input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Make prediction using deployed model"""
        try:
            service_name = f"{model_name}_{model_version}".replace(".", "_")
            
            if service_name not in self.models:
                return {"error": "Model not found", "status": "error"}
            
            model_info = self.models[service_name]
            
            if model_info["status"] != "deployed":
                return {"error": "Model not deployed", "status": "error"}
            
            # Make prediction based on deployment platform
            if model_info["platform"] == "bentoml":
                return await self._predict_with_bentoml(model_info, input_data)
            elif model_info["platform"] == "ray_serve":
                return await self._predict_with_ray_serve(model_info, input_data)
            else:
                return {"error": "Unsupported deployment platform", "status": "error"}
                
        except Exception as e:
            logger.error(f"Prediction failed: {e}")
            return {"error": str(e), "status": "error"}

    async def _predict_with_bentoml(self, model_info: Dict[str, Any], 
                                  input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Make prediction using BentoML deployed model"""
        try:
            # Import BentoML HTTP client
            import httpx
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{model_info['endpoint']}/predict",
                    json=input_data,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return {
                        "prediction": response.json(),
                        "status": "success",
                        "model_endpoint": model_info['endpoint']
                    }
                else:
                    return {
                        "error": f"Prediction failed: {response.status_code}",
                        "status": "error"
                    }
                    
        except Exception as e:
            logger.error(f"BentoML prediction failed: {e}")
            return {"error": str(e), "status": "error"}

    async def _predict_with_ray_serve(self, model_info: Dict[str, Any], 
                                    input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Make prediction using Ray Serve deployed model"""
        try:
            # Import Ray Serve HTTP client
            import httpx
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    model_info['endpoint'],
                    json={"input": input_data},
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return {
                        "prediction": response.json(),
                        "status": "success",
                        "model_endpoint": model_info['endpoint']
                    }
                else:
                    return {
                        "error": f"Prediction failed: {response.status_code}",
                        "status": "error"
                    }
                    
        except Exception as e:
            logger.error(f"Ray Serve prediction failed: {e}")
            return {"error": str(e), "status": "error"}

    async def undeploy_model(self, model_name: str, model_version: str) -> Dict[str, Any]:
        """Undeploy a model"""
        try:
            service_name = f"{model_name}_{model_version}".replace(".", "_")
            
            if service_name not in self.models:
                return {"error": "Model not found", "status": "error"}
            
            model_info = self.models[service_name]
            
            if model_info["platform"] == "bentoml":
                return await self._undeploy_bentoml_model(service_name)
            elif model_info["platform"] == "ray_serve":
                return await self._undeploy_ray_serve_model(service_name)
            else:
                return {"error": "Unsupported deployment platform", "status": "error"}
                
        except Exception as e:
            logger.error(f"Model undeployment failed: {e}")
            return {"error": str(e), "status": "error"}

    async def _undeploy_bentoml_model(self, service_name: str) -> Dict[str, Any]:
        """Undeploy BentoML model"""
        try:
            # Delete BentoML deployment
            bentoml.deployment.delete(service_name)
            
            # Remove from local registry
            if service_name in self.models:
                del self.models[service_name]
            
            logger.info(f"BentoML model undeployed: {service_name}")
            return {"status": "success", "message": "Model undeployed successfully"}
            
        except Exception as e:
            logger.error(f"BentoML undeployment failed: {e}")
            return {"error": str(e), "status": "error"}

    async def _undeploy_ray_serve_model(self, service_name: str) -> Dict[str, Any]:
        """Undeploy Ray Serve model"""
        try:
            # Delete Ray Serve deployment
            serve.delete(service_name)
            
            # Remove from local registry
            if service_name in self.models:
                del self.models[service_name]
            
            logger.info(f"Ray Serve model undeployed: {service_name}")
            return {"status": "success", "message": "Model undeployed successfully"}
            
        except Exception as e:
            logger.error(f"Ray Serve undeployment failed: {e}")
            return {"error": str(e), "status": "error"}

    def get_deployment_status(self, model_name: str, model_version: str) -> Dict[str, Any]:
        """Get deployment status"""
        try:
            service_name = f"{model_name}_{model_version}".replace(".", "_")
            
            if service_name not in self.models:
                return {"error": "Model not found", "status": "error"}
            
            return self.models[service_name]
            
        except Exception as e:
            logger.error(f"Failed to get deployment status: {e}")
            return {"error": str(e), "status": "error"}

    def list_deployments(self) -> List[Dict[str, Any]]:
        """List all deployments"""
        try:
            return list(self.models.values())
            
        except Exception as e:
            logger.error(f"Failed to list deployments: {e}")
            return []

# Global deployment service instance
deployment_service = ModelDeploymentService()