#!/usr/bin/env python3
"""
EP4 AWS EKS MLOps Architecture Diagram Generator
------------------------------------------------
Generates a compact, high-legibility architecture diagram for the
EP4 AWS EKS MLOps Platform optimized for GitHub README display.

Target Output:
    assets/ep4-mlops-architecture.png

Usage:
    .venv/bin/python generate_architecture_diagram.py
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
    print("    Please install dependencies in your virtual environment:")
    print("    .venv/bin/pip install diagrams")
    print("    brew install graphviz")
    sys.exit(1)


def generate_diagram():
    os.makedirs("assets", exist_ok=True)
    output_filename = "assets/ep4-mlops-architecture"

    # Compact Graph Attributes (Eliminates excessive whitespace)
    graph_attr = {
        "fontsize": "24",
        "fontcolor": "#0F172A",
        "bgcolor": "white",
        "pad": "0.15",
        "splines": "spline",
        "nodesep": "0.45",
        "ranksep": "0.6",
        "fontname": "Helvetica-Bold",
        "compound": "true",
        "clusterrank": "local",
    }

    node_attr = {
        "fontname": "Helvetica-Bold",
        "fontsize": "13",
        "fontcolor": "#1E293B",
        "height": "1.2",
        "width": "1.2",
    }

    edge_attr = {
        "fontname": "Helvetica-Bold",
        "fontsize": "11",
        "fontcolor": "#334155",
    }

    cluster_style = {
        "fontname": "Helvetica-Bold",
        "fontsize": "13",
        "pencolor": "#94A3B8",
        "penwidth": "1.5",
        "margin": "12",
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
        # 1. External Perimeter: GitOps & Clients
        # -------------------------------------------------------------
        with Cluster("GitOps & Ingress Perimeter", graph_attr={"bgcolor": "#F8FAFC", **cluster_style}):
            github = Github("GitHub Repo\n(IaC & Manifests)")
            argocd = Argocd("ArgoCD Controller\n(App-of-Apps)")
            users = Users("Inference Clients\n(HTTPS)")
            alb = ALB("AWS Ingress\nALB")

        # -------------------------------------------------------------
        # 2. AWS Cloud - EKS Application Perimeter
        # -------------------------------------------------------------
        with Cluster("AWS EKS MLOps Cluster (Private 3-Tier VPC)", graph_attr={"bgcolor": "#F1F5F9", **cluster_style}):
            with Cluster("Control Plane", graph_attr={"bgcolor": "#FFFFFF", **cluster_style}):
                eks_cp = EKS("Private EKS\n(OIDC Provider)")

            with Cluster("Data Plane (Bottlerocket EC2 Nodes)", graph_attr={"bgcolor": "#FFFFFF", **cluster_style}):
                istio_gw = Istio("Istio Ingress Gateway\n& VirtualService")
                kserve_pod = Pod("KServe InferenceService\n(Scale-to-Zero / KPA)")
                karpenter_ctrl = Pod("Karpenter Autoscaler\n(Node Controller)")
                
                with Cluster("Observability Stack", graph_attr={"bgcolor": "#F8FAFC", **cluster_style}):
                    prom = Prometheus("Prometheus\nOperator")
                    grafana = Grafana("Grafana\nDashboards")
                    fluentbit = Fluentbit("Fluent Bit\nLog Shipper")

        # -------------------------------------------------------------
        # 3. Storage, Security & Spot Resilience
        # -------------------------------------------------------------
        with Cluster("Model Storage & Zero-Trust Security", graph_attr={"bgcolor": "#F8FAFC", **cluster_style}):
            irsa_role = IAMRole("IAM IRSA Role\n(Scoped Policy)")
            s3_bucket = S3("Private S3 Bucket\n(Model Store)")
            kms_key = KMS("AWS KMS CMK\n(Envelope Encryption)")

        with Cluster("Spot Resilience (AWS Infrastructure)", graph_attr={"bgcolor": "#F8FAFC", **cluster_style}):
            eventbridge = Eventbridge("EventBridge\n(Spot Events)")
            sqs_queue = SQS("Karpenter\nSQS Queue")

        # -------------------------------------------------------------
        # Data & Control Flow Edges
        # -------------------------------------------------------------

        # GitOps Flow
        github >> Edge(label="Git Push", color="#24292E", style="bold") >> argocd
        argocd >> Edge(label="Sync (App-of-Apps)", color="#EF7B4D", style="bold") >> eks_cp
        eks_cp >> Edge(label="Platform Add-ons", color="#326CE5", style="dashed") >> istio_gw
        eks_cp >> Edge(label="Deploy Pods", color="#326CE5", style="dashed") >> karpenter_ctrl

        # Client Inference Request Flow
        users >> Edge(label="HTTPS Request", color="#0284C7", style="bold") >> alb
        alb >> Edge(label="Target Routing", color="#0284C7", style="bold") >> istio_gw
        istio_gw >> Edge(label="mTLS Route", color="#0284C7", style="bold") >> kserve_pod

        # Model Loading & Zero-Trust Security
        kserve_pod >> Edge(label="IRSA OIDC", color="#DB2777", style="dashed") >> irsa_role
        irsa_role >> Edge(label="Read Model", color="#DB2777", style="dashed") >> s3_bucket
        s3_bucket >> Edge(label="KMS Decrypt", color="#DB2777", style="dotted") >> kms_key
        s3_bucket >> Edge(label="Load Weights", color="#0F172A", style="bold") >> kserve_pod

        # Spot Resilience & Autoscaling
        eventbridge >> Edge(label="Spot Event", color="#EA580C", style="bold") >> sqs_queue
        sqs_queue >> Edge(label="Poll SQS", color="#EA580C", style="bold") >> karpenter_ctrl
        karpenter_ctrl >> Edge(label="Provision / Drain", color="#EA580C", style="dashed") >> kserve_pod

        # Telemetry & Observability
        kserve_pod >> Edge(label="Metrics", color="#DC2626", style="dotted") >> prom
        prom >> Edge(color="#EA580C", style="solid") >> grafana
        kserve_pod >> Edge(label="Audit Logs", color="#059669", style="dotted") >> fluentbit

    print(f"[+] Architecture diagram generated successfully at: {output_filename}.png")


if __name__ == "__main__":
    generate_diagram()
