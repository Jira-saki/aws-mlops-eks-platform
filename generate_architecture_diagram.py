#!/usr/bin/env python3
"""
EP4 AWS EKS MLOps Architecture Diagram Generator
------------------------------------------------
Generates the architecture diagram for the EP4 AWS EKS MLOps Platform
using the `diagrams` Python library (https://diagrams.mingrammer.com/).

Target Output:
    assets/ep4-mlops-architecture.png

Prerequisites:
    1. Graphviz:
       - macOS:   brew install graphviz
       - Ubuntu:  sudo apt-get install graphviz
    2. Python dependencies:
       - pip install diagrams

Usage:
    python3 generate_architecture_diagram.py
"""

import os
import sys

try:
    from diagrams import Diagram, Cluster, Edge
    from diagrams.aws.compute import EKS
    from diagrams.aws.network import ALB
    from diagrams.aws.storage import S3
    from diagrams.aws.security import KMS, IAMRole
    from diagrams.aws.integration import SQS, Eventbridge
    from diagrams.k8s.compute import Pod
    from diagrams.onprem.vcs import Github
    from diagrams.onprem.gitops import Argocd
    from diagrams.onprem.network import Istio
    from diagrams.onprem.monitoring import Prometheus, Grafana
    from diagrams.onprem.logging import Fluentbit
    from diagrams.onprem.client import Users
except ImportError as e:
    print("[-] Missing required dependency:", e)
    print("    Please install required packages:")
    print("    pip install diagrams")
    print("    brew install graphviz (or sudo apt install graphviz)")
    sys.exit(1)


def generate_diagram():
    # Ensure assets directory exists
    os.makedirs("assets", exist_ok=True)
    output_filename = "assets/ep4-mlops-architecture"

    # Diagram Canvas Attributes
    graph_attr = {
        "fontsize": "26",
        "fontcolor": "#1E293B",
        "bgcolor": "#F8FAFC",
        "pad": "0.6",
        "splines": "spline",
        "nodesep": "0.7",
        "ranksep": "0.9",
        "fontname": "Helvetica-Bold",
        "center": "true",
    }

    node_attr = {
        "fontname": "Helvetica",
        "fontsize": "11",
        "fontcolor": "#1E293B",
    }

    edge_attr = {
        "fontname": "Helvetica",
        "fontsize": "10",
        "fontcolor": "#475569",
    }

    cluster_base_style = {
        "fontname": "Helvetica-Bold",
        "fontsize": "13",
        "pencolor": "#CBD5E1",
        "penwidth": "1.5",
        "margin": "20",
    }

    with Diagram(
        "EP4 AWS EKS MLOps Platform Architecture",
        filename=output_filename,
        outformat="png",
        show=False,
        direction="LR",
        graph_attr=graph_attr,
        node_attr=node_attr,
        edge_attr=edge_attr,
    ):
        # -------------------------------------------------------------
        # External Clients & GitOps Layer
        # -------------------------------------------------------------
        with Cluster("External & GitOps Perimeter", graph_attr={"bgcolor": "#FFFFFF", **cluster_base_style}):
            users = Users("Inference Clients\n(HTTPS)")
            github = Github("GitHub Repository\n(Manifests & IaC)")
            argocd = Argocd("ArgoCD Controller\n(App-of-Apps GitOps)")

        # -------------------------------------------------------------
        # AWS Cloud & 3-Tier VPC
        # -------------------------------------------------------------
        with Cluster("AWS Cloud (3-Tier VPC Perimeter)", graph_attr={"bgcolor": "#F1F5F9", **cluster_base_style}):
            # Tier 1: Public Subnet (Ingress)
            with Cluster("Public Ingress Subnet", graph_attr={"bgcolor": "#FFFFFF", **cluster_base_style}):
                alb = ALB("AWS Application\nLoad Balancer (ALB)")

            # Tier 2: Private Subnet (EKS Control & Data Planes)
            with Cluster("Private Application Subnet (EKS Cluster)", graph_attr={"bgcolor": "#FFFFFF", "margin": "25", **cluster_base_style}):
                with Cluster("Control Plane (Private)", graph_attr={"bgcolor": "#F8FAFC", **cluster_base_style}):
                    eks_cp = EKS("Private EKS Control Plane\n(OIDC Provider)")

                with Cluster("Data Plane (Bottlerocket EC2 Nodes)", graph_attr={"bgcolor": "#F8FAFC", "margin": "30", **cluster_base_style}):
                    with Cluster("Autoscaling Layer", graph_attr={"bgcolor": "#FFFFFF", **cluster_base_style}):
                        karpenter_ctrl = Pod("Karpenter Controller\n(Node Autoscaler)")

                    with Cluster("Service Mesh Layer", graph_attr={"bgcolor": "#FFFFFF", **cluster_base_style}):
                        istio_gw = Istio("Istio Ingress Gateway\n& VirtualService")

                    with Cluster("ML Serving Layer", graph_attr={"bgcolor": "#FFFFFF", **cluster_base_style}):
                        kserve_pod = Pod("KServe InferenceService\n(Knative / Scale-to-Zero)")

                    with Cluster("Observability Stack", graph_attr={"bgcolor": "#FFFFFF", **cluster_base_style}):
                        prom = Prometheus("Prometheus\nOperator")
                        grafana = Grafana("Grafana\nDashboards")
                        fluentbit = Fluentbit("Fluent Bit\nLog Shipper")

            # Tier 3: Storage & Security Perimeter
            with Cluster("Storage & Security Perimeter", graph_attr={"bgcolor": "#FFFFFF", **cluster_base_style}):
                irsa_role = IAMRole("IAM Roles for\nService Accounts (IRSA)")
                s3_bucket = S3("Private S3 Bucket\n(Model Artifacts)")
                kms_key = KMS("AWS KMS CMK\n(Envelope Encryption)")

            # Tier 4: Spot Resilience (AWS Infrastructure)
            with Cluster("Spot Resilience (AWS Infrastructure)", graph_attr={"bgcolor": "#FFFFFF", **cluster_base_style}):
                eventbridge = Eventbridge("Amazon EventBridge\n(EC2 Spot Events)")
                sqs_queue = SQS("Karpenter Interruption\nSQS Queue")

        # -------------------------------------------------------------
        # Data & Control Flow Definitions
        # -------------------------------------------------------------

        # 1. GitOps Continuous Delivery Flow
        github >> Edge(label="Git Push / PR", color="#24292E", style="bold") >> argocd
        argocd >> Edge(label="Sync Manifests (App-of-Apps)", color="#EF7B4D", style="bold") >> eks_cp
        eks_cp >> Edge(label="Apply Platform Add-ons", color="#326CE5", style="dashed") >> istio_gw
        eks_cp >> Edge(label="Deploy & Manage Pods", color="#326CE5", style="dashed") >> karpenter_ctrl
        karpenter_ctrl - Edge(color="#326CE5", style="dashed") - kserve_pod

        # 2. Client Inference Request Path
        users >> Edge(label="Inference Request", color="#007ACC", style="bold") >> alb
        alb >> Edge(label="Target Group Routing", color="#007ACC", style="bold") >> istio_gw
        istio_gw >> Edge(label="mTLS / Traffic Route", color="#007ACC", style="bold") >> kserve_pod

        # 3. Model Weight Retrieval with Zero-Trust (IRSA + KMS + S3)
        kserve_pod >> Edge(label="OIDC Token Exchange", color="#E7157B", style="dashed") >> irsa_role
        irsa_role >> Edge(label="Scoped S3 & KMS Policy", color="#E7157B", style="dashed") >> s3_bucket
        s3_bucket >> Edge(label="KMS CMK Decrypt", color="#E7157B", style="dotted") >> kms_key
        s3_bucket >> Edge(label="Download Model Weights", color="#232F3E", style="bold") >> kserve_pod

        # 4. Spot Resilience & Karpenter Node Lifecycle Management
        eventbridge >> Edge(color="#FF9900", style="bold", label="Spot Rebalance Event") >> sqs_queue
        sqs_queue >> Edge(color="darkorange", style="bold", label="Poll Interruption") >> karpenter_ctrl
        karpenter_ctrl >> Edge(color="darkorange", style="dashed", label="Provision / Drain") >> kserve_pod

        # 5. Observability & Telemetry Scraping
        kserve_pod >> Edge(label="Scrape Metrics", color="#E6522C", style="dotted") >> prom
        prom >> Edge(label="Query Metrics", color="#F46800", style="solid") >> grafana
        kserve_pod >> Edge(label="Audit Logs", color="#34D399", style="dotted") >> fluentbit

    print(f"[+] Architecture diagram generated successfully at: {output_filename}.png")


if __name__ == "__main__":
    generate_diagram()
