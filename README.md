![Build Status](https://github.com/Jira-saki/aws-mlops-eks-platform/workflows/DevSecOps%20Infrastructure%20Pipeline/badge.svg)
![Terraform](https://img.shields.io/badge/Terraform-1.x-7B42BC?logo=terraform)
![AWS EKS](https://img.shields.io/badge/AWS-EKS-FF9900?logo=amazonaws)
![Karpenter](https://img.shields.io/badge/Karpenter-Autoscaler-0052CC?logo=kubernetes&logoColor=white)
![ArgoCD](https://img.shields.io/badge/GitOps-ArgoCD-EF7B4D?logo=argo&logoColor=white)
![CKA](https://img.shields.io/badge/Kubernetes-CKA%20Certified-326CE5?logo=kubernetes&logoColor=white)

# AWS MLOps EKS Platform (EP4)

> 🎯 **Professional Roadmap & Certification Alignment**
> - **Completed:** ✅ **CKA (Certified Kubernetes Administrator)** — Certified (2026)
> - **Active Focus:** **AWS Certified Machine Learning – Associate (MLA)** | **AWS Certified Data Engineer – Associate (DEA)**
> - **Platform Target:** Secured, GitOps-driven **MLOps & Inference Platform PoC** — zero-trust data access, read-only Bottlerocket nodes, KServe model serving, and inference audit logging.

---

## Executive Summary

This repository is the **EP4 evolution** of a hardened AWS EKS baseline into a production-grade **MLOps inference platform**. It builds on the zero-trust EP2 security foundation and adds:

- **GitOps delivery** via ArgoCD (App-of-Apps bootstrap pattern)
- **Cost-optimised autoscaling** via Karpenter with Spot interruption handling (SQS + EventBridge)
- **ML model serving** via KServe with IRSA-scoped S3 model storage (KMS-encrypted)
- **Service mesh readiness** for mTLS and traffic management
- **Full observability** via kube-prometheus-stack (Prometheus Operator, Alertmanager, Grafana dashboards) + Fluent Bit log shipping

Security foundations inherited from EP2:

- Private EKS control plane (no public API endpoint)
- Bottlerocket immutable managed node groups (read-only root, no SSH)
- OIDC + IRSA for all workload identities
- AWS KMS CMKs for EBS and S3 envelope encryption
- CI gates: Terraform validate → Checkov (IaC) → Trivy (config/images)

---

## Hybrid Development Strategy

Two-phase validation approach to reduce cost and risk:

1. **Local sandbox ("Hobgoblin"):** KVM/QEMU hypervisor lab for OS hardening, cloud-init, and networking validation before touching AWS.
2. **AWS target:** Translate validated baselines into production EKS architecture (Bottlerocket, KMS, IRSA, Karpenter, ArgoCD).

![Hobgoblin Local Hypervisor Topology](assets/hob-lab2.png)

---

## Platform Architecture

### AWS Target Architecture

- 3-tier VPC segmentation (public ALB/WAF → private application subnets → isolated data subnets)
- Private EKS control plane with Bottlerocket managed node groups
- Karpenter autoscaler with EC2 Spot + On-Demand NodePools
- ArgoCD GitOps controller with App-of-Apps bootstrap
- KServe inference server backed by private S3 model storage
- **Istio** service mesh — Ingress Gateway, mTLS, and VirtualServices for KServe traffic routing

> 📐 **Architecture diagram coming soon** — EP4 target diagram (ArgoCD, KServe, Karpenter, S3 model store) will be added here.

### GitOps Flow

```text
Git Push (k8s-platform/ or k8s-workloads/)
        │
        ▼
  ArgoCD detects drift
        │
        ▼
  Sync → Kubernetes Apply
        │
        ├── Platform Apps (gitops/platform-apps/)
        │     └── Karpenter, Fluent Bit, Metrics Server, Service Mesh
        └── Workload Apps (gitops/workload-apps/)
              └── KServe InferenceServices, Model configs
```

---

## Security Control Matrix

| Domain | Control | Threats Addressed | Verification |
|---|---|---|---|
| Network Perimeter | 3-tier VPC + private API endpoint | Unauthorized control-plane access | Terraform spec / AWS CLI |
| Compute | Bottlerocket OS (immutable, read-only root) | Host compromise, container escape | CIS benchmarks / node spec |
| Identity & Access | IRSA per workload (KServe, Karpenter) | Credential leakage, over-privilege | IAM policy audit / OIDC |
| Data Protection | KMS CMKs for S3 (models) + EBS (volumes) | Unencrypted artefacts & secrets | KMS policy inspection |
| Autoscaler Safety | SQS + EventBridge Spot interruption queue | Workload disruption on Spot reclaim | Karpenter draining logs |
| Supply Chain | Checkov (IaC) + Trivy (config) | Misconfigs, vulnerable images | GitHub Actions pipeline |

---

## Project Structure

```text
.
├── .github/workflows/          # CI: Terraform validate, Checkov, Trivy
├── assets/                     # Architecture diagrams
├── cloud-init/                 # Local sandbox (Hobgoblin) cloud-init configs
│
├── gitops/                     # ArgoCD App-of-Apps manifests
│   ├── bootstrap/              # Root ArgoCD Application (bootstraps all apps)
│   ├── platform-apps/          # Platform-level ArgoCD Applications
│   └── workload-apps/          # ML workload ArgoCD Applications
│
├── k8s-platform/               # Platform Kubernetes manifests (synced by ArgoCD)
│   ├── argocd/                 # ArgoCD install & project manifests
│   ├── karpenter/              # EC2NodeClass + NodePool definitions
│   ├── ml-serving/             # KServe + Knative Serving manifests
│   ├── observability/          # Prometheus Operator, Grafana dashboards, Fluent Bit
│   └── service-mesh/           # Istio Control Plane & Ingress Gateway manifests
│
├── k8s-workloads/              # ML workload manifests (synced by ArgoCD)
│   ├── models/                 # KServe InferenceService definitions
│   └── networking/             # VirtualService, Gateway, NetworkPolicy
│
├── terraform/
│   ├── environments/
│   │   ├── local-hob/          # Hobgoblin sandbox environment
│   │   └── prod/               # AWS production environment
│   └── modules/
│       ├── compute/            # EC2 bastion / self-managed nodes
│       ├── ecr/                # Elastic Container Registry
│       ├── eks/                # EKS cluster + Bottlerocket node groups
│       ├── iam-irsa/           # OIDC-federated IAM roles (KServe, Karpenter)
│       ├── network/            # Security groups, NACLs
│       ├── observability/      # CloudWatch, log groups
│       ├── s3-ml-models/       # Private S3 bucket + KMS + lifecycle
│       ├── security/           # KMS CMKs, secrets
│       ├── sqs-karpenter/      # Spot interruption SQS + EventBridge rules
│       ├── storage/            # EBS / EFS configs
│       └── vpc/                # 3-tier VPC, subnets, NAT, routing
│
├── tests/
│   ├── k6/                     # Load tests for inference endpoints
│   └── metrics-validation/     # Prometheus metric assertion scripts
│
└── README.md
```

---

## DevSecOps CI/CD Pipeline

```text
[ Git Push / PR ]
       │
       ▼
[ 1. Terraform Format & Validate ]
       │
       ▼
[ 2. Checkov IaC Hardening Scan ]
       │
       ▼
[ 3. Trivy Vulnerability Scan ]
       │
       ▼
┌───────────────────────────────┐
│     Security Gates Passed?    │
└───────────────────────────────┘
    │                       │
   YES                      NO
    │                       │
    ▼                       ▼
[ Approved for Merge ]   [ Block Pipeline & Alert ]
    │
    ▼
[ ArgoCD Auto-Sync → Cluster ]
```

---

## Quick Start (Validate Only)

**Prerequisites:** `terraform >= 1.5`, AWS CLI v2 (configured), `kubectl >= 1.28`, `helm >= 3.x`, `argocd CLI`.

```bash
git clone https://github.com/Jira-saki/aws-mlops-eks-platform.git
cd aws-mlops-eks-platform/terraform/environments/prod
terraform fmt -check
terraform init -backend=false
terraform validate
```

Deploy (review plan before apply):

```bash
terraform plan -out=tfplan
terraform apply tfplan
```

Verify cluster and bootstrap ArgoCD:

```bash
# Connect to cluster
aws eks update-kubeconfig --region ap-northeast-1 --name ep4-mlops-eks
kubectl get nodes -o wide

# Bootstrap ArgoCD (after cluster is ready)
kubectl apply -f k8s-platform/argocd/
kubectl apply -f gitops/bootstrap/
```

Teardown:

```bash
terraform destroy -auto-approve
```

---

## EP Roadmap

| Episode | Milestone | Status |
|---|---|---|
| EP1 | Local KVM/QEMU Hobgoblin Lab | ✅ Done |
| EP2 | Hardened EKS Baseline (zero-trust, Bottlerocket, KMS, IRSA) | ✅ Done |
| EP3 | Data Platform (Fluent Bit, Metrics Server, Observability) | ✅ Done |
| **EP4** | **MLOps Inference Platform (Karpenter, KServe, ArgoCD GitOps, S3 model store)** | 🚧 **In Progress** |
| EP5 | Production ML Serving (canary inference, A/B routing, cost dashboards) | 🔜 Planned |

### EP4 Scope (This Repository)

**Implemented:**
- EP4 platform directory scaffold (GitOps, k8s-platform, k8s-workloads, tests)
- Karpenter manifests migrated to `k8s-platform/karpenter/`
- Observability manifests migrated to `k8s-platform/observability/`
- `terraform/modules/iam-irsa` — OIDC IRSA roles for KServe & Karpenter
- `terraform/modules/sqs-karpenter` — Spot interruption SQS + EventBridge
- `terraform/modules/s3-ml-models` — Private S3 model store with KMS + lifecycle

**Upcoming:**
- ArgoCD bootstrap App-of-Apps manifests
- KServe ClusterServingRuntime + InferenceService definitions
- Service mesh mTLS policies
- k6 load tests for inference endpoints

---

## Release & Tagging

```bash
git tag -a v2.0.0-ep4-scaffold -m "EP4 MLOps platform scaffold"
git push origin main --tags
```