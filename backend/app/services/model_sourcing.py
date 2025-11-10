# backend/app/services/model_sourcing.py

class ModelSourcingService:
    def __init__(self):
        self.model_sources = {
            "huggingface_hub": HuggingFaceHubSource(),
            "tensorflow_hub": TensorFlowHubSource(),
            "pytorch_hub": PyTorchHubSource(),
            "openmmlab": OpenMMLabSource(),
            "modelscope": ModelScopeSource(),
            "onnx_model_zoo": ONNXModelZooSource(),
            "aws_sagemaker_marketplace": AWSSageMakerMarketplaceSource(),
            "azure_model_catalog": AzureModelCatalogSource(),
            "google_ai_hub": GoogleAIHubSource()
        }