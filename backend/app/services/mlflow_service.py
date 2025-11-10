# backend/app/services/mlflow_service.py
import mlflow
import mlflow.sklearn
import mlflow.pytorch
import mlflow.tensorflow
from mlflow.tracking import MlflowClient
from typing import Dict, Any, Optional, List
import json
import os
from datetime import datetime
from app.core.config import settings
from app.core.logging import logger

class MLflowService:
    def __init__(self):
        self.tracking_uri = settings.MLFLOW_TRACKING_URI
        self.artifact_location = settings.MLFLOW_ARTIFACT_LOCATION
        self.experiment_name = settings.MLFLOW_EXPERIMENT_NAME
        self.client = MlflowClient(tracking_uri=self.tracking_uri)
        
        # Set up MLflow
        mlflow.set_tracking_uri(self.tracking_uri)
        self._setup_experiment()

    def _setup_experiment(self):
        """Setup MLflow experiment"""
        try:
            experiment = mlflow.get_experiment_by_name(self.experiment_name)
            if experiment is None:
                experiment_id = mlflow.create_experiment(
                    self.experiment_name,
                    artifact_location=self.artifact_location
                )
                logger.info(f"Created MLflow experiment: {self.experiment_name}")
            else:
                experiment_id = experiment.experiment_id
                logger.info(f"Using existing MLflow experiment: {self.experiment_name}")
            
            mlflow.set_experiment(self.experiment_name)
            return experiment_id
            
        except Exception as e:
            logger.error(f"Failed to setup MLflow experiment: {e}")
            raise

    def start_run(self, user_id: str, model_name: str, 
                  tags: Optional[Dict[str, Any]] = None) -> str:
        """Start a new MLflow run"""
        try:
            run_name = f"{model_name}_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            default_tags = {
                "user_id": user_id,
                "model_name": model_name,
                "environment": settings.ENVIRONMENT,
                "created_at": datetime.now().isoformat()
            }
            
            if tags:
                default_tags.update(tags)
            
            run = mlflow.start_run(run_name=run_name, tags=default_tags)
            logger.info(f"Started MLflow run: {run.info.run_id}")
            return run.info.run_id
            
        except Exception as e:
            logger.error(f"Failed to start MLflow run: {e}")
            raise

    def log_parameters(self, params: Dict[str, Any]):
        """Log parameters to MLflow"""
        try:
            for key, value in params.items():
                mlflow.log_param(key, value)
            logger.info(f"Logged {len(params)} parameters to MLflow")
            
        except Exception as e:
            logger.error(f"Failed to log parameters: {e}")
            raise

    def log_metrics(self, metrics: Dict[str, float], step: Optional[int] = None):
        """Log metrics to MLflow"""
        try:
            for key, value in metrics.items():
                if step is not None:
                    mlflow.log_metric(key, value, step=step)
                else:
                    mlflow.log_metric(key, value)
            logger.info(f"Logged {len(metrics)} metrics to MLflow")
            
        except Exception as e:
            logger.error(f"Failed to log metrics: {e}")
            raise

    def log_model(self, model: Any, model_name: str, 
                  registered_model_name: Optional[str] = None,
                  input_example: Optional[Any] = None,
                  signature: Optional[Any] = None):
        """Log model to MLflow"""
        try:
            # Determine model flavor based on model type
            if hasattr(model, 'state_dict'):  # PyTorch model
                mlflow.pytorch.log_model(
                    model, 
                    model_name,
                    registered_model_name=registered_model_name,
                    input_example=input_example,
                    signature=signature
                )
            elif hasattr(model, 'save'):  # TensorFlow/Keras model
                mlflow.tensorflow.log_model(
                    model,
                    model_name,
                    registered_model_name=registered_model_name,
                    input_example=input_example,
                    signature=signature
                )
            else:  # Scikit-learn or other models
                mlflow.sklearn.log_model(
                    model,
                    model_name,
                    registered_model_name=registered_model_name,
                    input_example=input_example,
                    signature=signature
                )
            
            logger.info(f"Logged model: {model_name}")
            
        except Exception as e:
            logger.error(f"Failed to log model: {e}")
            raise

    def log_artifact(self, local_path: str, artifact_path: Optional[str] = None):
        """Log artifact to MLflow"""
        try:
            mlflow.log_artifact(local_path, artifact_path)
            logger.info(f"Logged artifact: {local_path}")
            
        except Exception as e:
            logger.error(f"Failed to log artifact: {e}")
            raise

    def register_model(self, model_name: str, run_id: str, 
                       model_path: str, tags: Optional[Dict[str, str]] = None):
        """Register model in MLflow Model Registry"""
        try:
            model_version = mlflow.register_model(
                model_uri=f"runs:/{run_id}/{model_path}",
                name=model_name,
                tags=tags
            )
            
            logger.info(f"Registered model: {model_name} version {model_version.version}")
            return model_version
            
        except Exception as e:
            logger.error(f"Failed to register model: {e}")
            raise

    def transition_model_stage(self, model_name: str, version: int, 
                                stage: str, description: Optional[str] = None):
        """Transition model to different stage"""
        try:
            self.client.transition_model_version_stage(
                name=model_name,
                version=version,
                stage=stage,
                description=description
            )
            
            logger.info(f"Transitioned model {model_name} v{version} to {stage}")
            
        except Exception as e:
            logger.error(f"Failed to transition model stage: {e}")
            raise

    def get_model_version(self, model_name: str, stage: str = "Production"):
        """Get model version by stage"""
        try:
            latest_version = self.client.get_latest_versions(
                model_name, 
                stages=[stage]
            )
            
            if latest_version:
                return latest_version[0]
            return None
            
        except Exception as e:
            logger.error(f"Failed to get model version: {e}")
            return None

    def log_feature_importance(self, feature_names: List[str], 
                              importance_scores: List[float]):
        """Log feature importance"""
        try:
            # Create feature importance dictionary
            feature_importance = dict(zip(feature_names, importance_scores))
            
            # Log as JSON artifact
            importance_path = "/tmp/feature_importance.json"
            with open(importance_path, 'w') as f:
                json.dump(feature_importance, f, indent=2)
            
            mlflow.log_artifact(importance_path, "feature_importance")
            logger.info("Logged feature importance")
            
        except Exception as e:
            logger.error(f"Failed to log feature importance: {e}")

    def log_training_curves(self, train_losses: List[float], 
                           val_losses: List[float], 
                           train_accuracies: Optional[List[float]] = None,
                           val_accuracies: Optional[List[float]] = None):
        """Log training curves"""
        try:
            for epoch, (train_loss, val_loss) in enumerate(zip(train_losses, val_losses)):
                mlflow.log_metric("train_loss", train_loss, step=epoch)
                mlflow.log_metric("val_loss", val_loss, step=epoch)
                
                if train_accuracies and val_accuracies:
                    mlflow.log_metric("train_accuracy", train_accuracies[epoch], step=epoch)
                    mlflow.log_metric("val_accuracy", val_accuracies[epoch], step=epoch)
            
            logger.info("Logged training curves")
            
        except Exception as e:
            logger.error(f"Failed to log training curves: {e}")

    def end_run(self, status: str = "FINISHED"):
        """End MLflow run"""
        try:
            mlflow.end_run(status=status)
            logger.info(f"Ended MLflow run with status: {status}")
            
        except Exception as e:
            logger.error(f"Failed to end MLflow run: {e}")

    def search_runs(self, experiment_ids: List[str], 
                   filter_string: str = "",
                   order_by: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """Search MLflow runs"""
        try:
            runs = self.client.search_runs(
                experiment_ids=experiment_ids,
                filter_string=filter_string,
                order_by=order_by
            )
            
            return [run.to_dictionary() for run in runs]
            
        except Exception as e:
            logger.error(f"Failed to search runs: {e}")
            return []

# Global MLflow service instance
mlflow_service = MLflowService()