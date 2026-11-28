# MLOps & High-Throughput Model Serving

## Feature Stores & Feast
Training-serving skew occurs when features computed during offline model training differ from those computed in real-time inference. **Feature Stores** like **Feast** solve this by maintaining a dual-store architecture: an offline store (Snowflake, BigQuery, or Apache Iceberg) for batch training and a low-latency online store (Redis or DynamoDB) for real-time inference.

## LLM & ML Inference Optimization
Serving Large Language Models at scale requires specialized runtimes:
- **vLLM**: Introduces **PagedAttention**, managing KV-cache memory in non-contiguous blocks to increase throughput by 2–4x and support continuous batching.
- **TensorRT-LLM**: Compiles transformer graphs into optimized CUDA kernels with FP8/INT8 quantization for NVIDIA GPUs.

## Deployment Strategies & Monitoring
- **Canary Deployments**: Route 5% of production traffic to a new model version while monitoring latency and accuracy before full rollout.
- **Shadow Deployments**: Mirror live traffic to a candidate model without returning its predictions to users, enabling risk-free evaluation.
- **Drift Detection**: Continuously track **data drift** (input feature distribution shifts via PSI or KL divergence) and **concept drift** (degradation in prediction accuracy) using Prometheus alerts.
