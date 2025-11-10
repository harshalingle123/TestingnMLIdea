# backend/app/services/claude_service.py
import asyncio
import json
from typing import Dict, Any, Optional, List
from anthropic import AsyncAnthropic
from app.core.config import settings
from app.core.logging import logger

class ClaudeAIService:
    def __init__(self):
        self.client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = settings.CLAUDE_MODEL
        self.max_tokens = settings.CLAUDE_MAX_TOKENS
        self.temperature = settings.CLAUDE_TEMPERATURE

    async def analyze_dataset(self, dataset_info: Dict[str, Any]) -> Dict[str, Any]:
        """Use Claude to analyze dataset and provide insights"""
        try:
            prompt = f"""
            Analyze the following dataset and provide insights:
            
            Dataset Name: {dataset_info.get('name', 'Unknown')}
            Rows: {dataset_info.get('row_count', 0)}
            Columns: {dataset_info.get('column_count', 0)}
            File Size: {dataset_info.get('file_size', 0)} bytes
            
            Preview Data:
            {json.dumps(dataset_info.get('preview_data', {}), indent=2)}
            
            Please provide:
            1. Data quality assessment
            2. Recommended preprocessing steps
            3. Suitable machine learning tasks
            4. Feature engineering suggestions
            5. Potential challenges
            
            Return the analysis in JSON format.
            """
            
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )
            
            analysis = response.content[0].text
            return json.loads(analysis)
            
        except Exception as e:
            logger.error(f"Claude dataset analysis failed: {e}")
            return {"error": str(e), "status": "failed"}

    async def suggest_model_architecture(self, task_type: str, dataset_info: Dict[str, Any]) -> Dict[str, Any]:
        """Get Claude's suggestions for model architecture"""
        try:
            prompt = f"""
            Suggest an optimal machine learning model architecture for the following task:
            
            Task Type: {task_type}
            Dataset Info: {json.dumps(dataset_info, indent=2)}
            
            Please provide:
            1. Recommended model architecture
            2. Hyperparameter suggestions
            3. Training strategy
            4. Evaluation metrics
            5. Deployment considerations
            
            Return the suggestions in JSON format.
            """
            
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )
            
            suggestions = response.content[0].text
            return json.loads(suggestions)
            
        except Exception as e:
            logger.error(f"Claude model architecture suggestion failed: {e}")
            return {"error": str(e), "status": "failed"}

    async def explain_model_performance(self, metrics: Dict[str, Any]) -> str:
        """Get Claude's explanation of model performance metrics"""
        try:
            prompt = f"""
            Explain the following model performance metrics in simple terms:
            
            Metrics: {json.dumps(metrics, indent=2)}
            
            Please provide:
            1. Overall performance assessment
            2. Strengths and weaknesses
            3. Areas for improvement
            4. Comparison to baseline expectations
            
            Keep the explanation concise and actionable.
            """
            
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=1000,
                temperature=self.temperature,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )
            
            return response.content[0].text
            
        except Exception as e:
            logger.error(f"Claude performance explanation failed: {e}")
            return f"Error generating explanation: {str(e)}"

    async def generate_training_code(self, model_config: Dict[str, Any]) -> str:
        """Generate training code using Claude"""
        try:
            prompt = f"""
            Generate a complete Python training script for the following model configuration:
            
            Configuration: {json.dumps(model_config, indent=2)}
            
            Requirements:
            1. Use PyTorch or TensorFlow as specified
            2. Include data preprocessing
            3. Implement proper training loop
            4. Add validation and testing
            5. Include model saving/loading
            6. Add comprehensive logging
            7. Follow MLOps best practices
            
            Return only the Python code without explanations.
            """
            
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )
            
            return response.content[0].text
            
        except Exception as e:
            logger.error(f"Claude code generation failed: {e}")
            return f"# Error generating code: {str(e)}"

    async def monitor_model_drift(self, current_stats: Dict[str, Any], 
                                 baseline_stats: Dict[str, Any]) -> Dict[str, Any]:
        """Use Claude to analyze model drift"""
        try:
            prompt = f"""
            Analyze model drift between baseline and current statistics:
            
            Baseline Statistics: {json.dumps(baseline_stats, indent=2)}
            Current Statistics: {json.dumps(current_stats, indent=2)}
            
            Please provide:
            1. Drift detection results
            2. Severity assessment
            3. Root cause analysis
            4. Recommended actions
            5. Re-training suggestions
            
            Return the analysis in JSON format.
            """
            
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )
            
            drift_analysis = response.content[0].text
            return json.loads(drift_analysis)
            
        except Exception as e:
            logger.error(f"Claude drift analysis failed: {e}")
            return {"error": str(e), "status": "failed"}