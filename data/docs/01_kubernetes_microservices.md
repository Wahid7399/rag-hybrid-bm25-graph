# Kubernetes & Microservices Orchestration

## Overview
Kubernetes (K8s) is an open-source container orchestration platform that automates deployment, scaling, and management of containerized microservices. A Kubernetes cluster consists of a Control Plane (kube-apiserver, etcd, kube-scheduler, kube-controller-manager) and Worker Nodes running kubelet, kube-proxy, and a container runtime such as containerd.

## Core Workload Primitives
- **Pod**: The smallest deployable unit in Kubernetes, encapsulating one or more tightly coupled containers sharing network namespace and storage volumes.
- **Deployment**: Declarative controller managing stateless ReplicaSets, enabling zero-downtime rolling updates and instant rollbacks.
- **StatefulSet**: Manages stateful applications requiring stable network identities and persistent volume claims (PVCs), such as Apache Kafka brokers or PostgreSQL replicas.

## Autoscaling Mechanisms
Kubernetes supports three complementary scaling dimensions:
1. **Horizontal Pod Autoscaler (HPA)**: Automatically scales pod replicas based on CPU utilization, memory, or custom metrics scraped by Prometheus.
2. **Vertical Pod Autoscaler (VPA)**: Adjusts CPU and memory resource requests and limits for containers based on historical usage.
3. **Cluster Autoscaler / Karpenter**: Provisions or terminates underlying cloud compute nodes when pods become unschedulable.

## Service Mesh & Istio
For microservices requiring mutual TLS (mTLS), fine-grained traffic splitting (canary releases), and circuit breaking, organizations deploy **Istio** as a service mesh. Istio injects Envoy sidecar proxies alongside each Pod, enforcing Zero Trust security policies and emitting distributed telemetry to OpenTelemetry and Prometheus.
