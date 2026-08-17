# Local-First Prototyping Checklist (Hobgoblin Lab)

> 💡 **กลยุทธ์ Local-First Prototyping**
> พัฒนาและทดสอบความถูกต้องของ Kubernetes Manifests, Helm Configurations และ GitOps Workflow บน Local Cluster (Hobgoblin Lab) ให้เสร็จสมบูรณ์ก่อน deploy ขึ้น AWS EKS จริง เพื่อความรวดเร็วและประหยัดค่าใช้จ่ายคลาวด์ 100%

---

## 1. ขอบเขตการทดสอบบน Hobgoblin (Testing Scope Matrix)

### ✅ สิ่งที่ทดสอบบน Hobgoblin ได้ 100% (Local Environment)

- **ArgoCD GitOps Flow:** ทดสอบ Root Application (App-of-Apps pattern) ให้ pull และ sync manifests จาก Git เข้าสู่ Local Cluster โดยอัตโนมัติ
- **Service Mesh (Istio):** ทดสอบ Istio Ingress Gateway, VirtualService, Traffic Routing และ mTLS ระหว่าง Services
- **ML Serving (Knative + KServe):** ทดสอบ KServe Controller, Knative Serving, KPA (Knative Pod Autoscaler) และฟังก์ชัน **Scale-to-Zero**
- **Observability:** ทดสอบ `kube-prometheus-stack` (Prometheus Operator, Grafana Dashboards, Alertmanager) สำหรับดึงและแสดง Metrics
- **Stress Testing:** ใช้ `k6` หรือ `hey` ยิงทดสอบ Inference Endpoint ภายในเครื่อง เพื่อสังเกตพฤติกรรมการ Scale Pod และบันทึก Metrics ลง Grafana

### ⚠️ สิ่งที่ต้อง Mock หรือเว้นไว้ทดสอบบน AWS EKS

- **Model Storage:** บน Hobgoblin ให้ใช้ **MinIO** (S3-compatible storage) ภายในคลัสเตอร์แทน AWS S3 สำหรับเก็บ Model Weights
- **Workload Identity:** ใช้ Kubernetes Secret / ServiceAccount มาตรฐานแทน AWS IAM Roles for Service Accounts (IRSA)
- **Node Autoscaler:** Karpenter ต้องเรียก AWS EC2 API และ SQS Interruption Queue ดังนั้นบน Hobgoblin จะทดสอบเฉพาะระดับ **Pod Autoscaling (KPA / HPA)** ส่วน Node Provisioning จะเปิดใช้เมื่อย้ายขึ้น AWS EKS จริง

---

## 2. ลำดับขั้นตอนการเริ่มบน Hobgoblin (Execution Checklist)

- [ ] **Phase 1: Boot Environment**
  - [ ] สตาร์ต Virtual Machines บน KVM/QEMU Hypervisor (Hobgoblin Lab)
  - [ ] ตรวจสอบความพร้อมของ Local Kubernetes Cluster
    ```bash
    kubectl get nodes -o wide
    ```

- [ ] **Phase 2: Bootstrap ArgoCD**
  - [ ] รันคำสั่งติดตั้ง ArgoCD แบบ Minimal ลงใน Local Cluster
    ```bash
    kubectl apply -f k8s-platform/argocd/
    ```
  - [ ] Apply Root Application เพื่อให้ ArgoCD เริ่มดึง Platform Add-ons
    ```bash
    kubectl apply -f gitops/bootstrap/
    ```

- [ ] **Phase 3: Deploy Platform Add-ons ผ่าน GitOps**
  - [ ] สั่ง Sync `k8s-platform/service-mesh` (Istio Control Plane & Gateway)
  - [ ] สั่ง Sync `k8s-platform/ml-serving` (Knative Serving & KServe Controller)
  - [ ] สั่ง Sync `k8s-platform/observability` (Prometheus Operator & Grafana Dashboards)

- [ ] **Phase 4: Deploy & Validate Workload**
  - [ ] Deploy ตัวอย่าง Model ใน `k8s-workloads/models/` (เช่น Scikit-Learn หรือ PyTorch InferenceService)
  - [ ] ยิง Request ผ่าน Istio Ingress Gateway เพื่อทดสอบ **Cold Start (Scale from 0 to 1)**

- [ ] **Phase 5: Execute Load & Stress Test**
  - [ ] รันสคริปต์ทดสอบโหลดเพื่อดูการ Scale Pod และ Response Time
    ```bash
    # ตัวอย่างการรัน k6 load test
    k6 run tests/k6/inference_load_test.js
    ```
  - [ ] ตรวจสอบ Metrics & Latency บน Grafana Dashboard

- [ ] **Phase 6: Production Promotion to AWS EKS**
  - [ ] เมื่อ Manifests ทุกส่วนทำงานได้นิ่งและสมบูรณ์บน Hobgoblin แล้ว ดำเนินการ Apply Terraform สำหรับ AWS Infrastructure จริง (EKS, Bottlerocket, Karpenter, S3 + KMS)
    ```bash
    cd terraform/environments/prod
    terraform plan -out=tfplan
    terraform apply tfplan
    ```
