# backend/app/services/dataset_discovery.py
import aiohttp
import asyncio
from typing import List, Dict, Any, Optional
from datasets import load_dataset_list, load_dataset
from kaggle.api.kaggle_api_extended import KaggleApi
import huggingface_hub
from app.core.config import settings
from app.core.logging import logger

class DatasetDiscoveryService:
    def __init__(self):
        self.hf_hub = huggingface_hub.HfApi()
        self.kaggle_api = KaggleApi()
        self.kaggle_api.authenticate()
        
    async def search_huggingface_datasets(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search Hugging Face datasets"""
        try:
            datasets = self.hf_hub.list_datasets(
                filter=huggingface_hub.DatasetFilter(search=query),
                limit=limit
            )
            
            results = []
            for dataset in datasets:
                results.append({
                    "id": dataset.id,
                    "name": dataset.id.split("/")[-1],
                    "description": getattr(dataset, 'description', 'No description'),
                    "downloads": getattr(dataset, 'downloads', 0),
                    "tags": getattr(dataset, 'tags', []),
                    "source": "huggingface",
                    "url": f"https://huggingface.co/datasets/{dataset.id}"
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Hugging Face dataset search failed: {e}")
            return []

    async def search_kaggle_datasets(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search Kaggle datasets"""
        try:
            datasets = self.kaggle_api.dataset_list(search=query, max_size=limit)
            
            results = []
            for dataset in datasets:
                results.append({
                    "id": dataset.ref,
                    "name": dataset.title,
                    "description": getattr(dataset, 'subtitle', 'No description'),
                    "downloads": getattr(dataset, 'downloadCount', 0),
                    "tags": getattr(dataset, 'tags', []),
                    "source": "kaggle",
                    "url": f"https://www.kaggle.com/{dataset.ref}",
                    "size": getattr(dataset, 'totalBytes', 0)
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Kaggle dataset search failed: {e}")
            return []

    async def search_tensorflow_datasets(self, query: str) -> List[Dict[str, Any]]:
        """Search TensorFlow datasets"""
        try:
            import tensorflow_datasets as tfds
            
            builders = tfds.list_builders()
            results = []
            
            for builder_name in builders:
                if query.lower() in builder_name.lower():
                    info = tfds.builder(builder_name).info
                    results.append({
                        "id": builder_name,
                        "name": builder_name,
                        "description": info.description,
                        "features": list(info.features.keys()) if info.features else [],
                        "splits": list(info.splits.keys()) if info.splits else [],
                        "source": "tensorflow",
                        "url": f"https://www.tensorflow.org/datasets/catalog/{builder_name}"
                    })
            
            return results
            
        except Exception as e:
            logger.error(f"TensorFlow datasets search failed: {e}")
            return []

    async def search_azure_open_datasets(self, query: str) -> List[Dict[str, Any]]:
        """Search Azure Open Datasets"""
        try:
            # Azure Open Datasets API
            azure_datasets = [
                {
                    "id": "open-datasets-microsoft",
                    "name": "Microsoft Open Datasets",
                    "description": "Curated open datasets from Microsoft",
                    "categories": ["weather", "geography", "demographics"],
                    "source": "azure",
                    "url": "https://azure.microsoft.com/en-us/services/open-datasets/"
                }
            ]
            
            # Filter based on query
            return [ds for ds in azure_datasets if query.lower() in ds['description'].lower()]
            
        except Exception as e:
            logger.error(f"Azure datasets search failed: {e}")
            return []

    async def search_comprehensive_datasets(self, query: str, sources: List[str] = None) -> Dict[str, List[Dict[str, Any]]]:
        """Search across multiple dataset sources"""
        if sources is None:
            sources = ["huggingface", "kaggle", "tensorflow", "azure"]
        
        tasks = []
        
        if "huggingface" in sources:
            tasks.append(self.search_huggingface_datasets(query))
        if "kaggle" in sources:
            tasks.append(self.search_kaggle_datasets(query))
        if "tensorflow" in sources:
            tasks.append(self.search_tensorflow_datasets(query))
        if "azure" in sources:
            tasks.append(self.search_azure_open_datasets(query))
        
        results = await asyncio.gather(*tasks)
        
        return {
            "huggingface": results[0] if "huggingface" in sources else [],
            "kaggle": results[1] if "kaggle" in sources else [],
            "tensorflow": results[2] if "tensorflow" in sources else [],
            "azure": results[3] if "azure" in sources else [],
            "query": query,
            "total_results": sum(len(result) for result in results)
        }

    async def preview_dataset(self, source: str, dataset_id: str) -> Dict[str, Any]:
        """Get dataset preview/sample"""
        try:
            if source == "huggingface":
                dataset = load_dataset(dataset_id, split="train[:100]")
                return {
                    "features": dataset.features,
                    "num_rows": len(dataset),
                    "sample_data": dataset[:5] if len(dataset) > 5 else dataset[:]
                }
            
            elif source == "kaggle":
                # Download and preview first few rows
                import pandas as pd
                self.kaggle_api.dataset_download_files(dataset_id, path="/tmp", unzip=True)
                
                # Find CSV files
                import glob
                csv_files = glob.glob(f"/tmp/{dataset_id.split('/')[-1]}/*.csv")
                if csv_files:
                    df = pd.read_csv(csv_files[0], nrows=5)
                    return {
                        "columns": df.columns.tolist(),
                        "dtypes": df.dtypes.to_dict(),
                        "sample_data": df.to_dict(orient="records")
                    }
            
            return {"error": "Preview not available for this source"}
            
        except Exception as e:
            logger.error(f"Dataset preview failed: {e}")
            return {"error": str(e)}