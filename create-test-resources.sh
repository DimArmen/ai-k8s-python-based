#!/bin/bash
# Create test K8s resources to practice troubleshooting
# These intentionally have various issues for learning

echo "Creating test Kubernetes resources with common issues..."

# Create a test namespace
kubectl create namespace troubleshoot-test 2>/dev/null || echo "Namespace already exists"

# 1. Pod with wrong image (ImagePullBackOff)
cat <<EOF | kubectl apply -f -
apiVersion: v1
kind: Pod
metadata:
  name: bad-image-pod
  namespace: troubleshoot-test
  labels:
    app: test
spec:
  containers:
  - name: app
    image: nginx:this-tag-does-not-exist
    ports:
    - containerPort: 80
EOF

# 2. Pod with insufficient memory (OOMKilled scenario)
cat <<EOF | kubectl apply -f -
apiVersion: v1
kind: Pod
metadata:
  name: memory-limit-pod
  namespace: troubleshoot-test
  labels:
    app: test
spec:
  containers:
  - name: app
    image: nginx:latest
    resources:
      limits:
        memory: "10Mi"
      requests:
        memory: "5Mi"
EOF

# 3. Deployment with wrong selector (no pods)
cat <<EOF | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mismatched-selector
  namespace: troubleshoot-test
spec:
  replicas: 3
  selector:
    matchLabels:
      app: wrong-label
  template:
    metadata:
      labels:
        app: correct-label
    spec:
      containers:
      - name: nginx
        image: nginx:latest
        ports:
        - containerPort: 80
EOF

# 4. Service with no matching pods (no endpoints)
cat <<EOF | kubectl apply -f -
apiVersion: v1
kind: Service
metadata:
  name: no-endpoints-service
  namespace: troubleshoot-test
spec:
  selector:
    app: nonexistent-app
  ports:
  - port: 80
    targetPort: 8080
EOF

# 5. Pod with failing readiness probe
cat <<EOF | kubectl apply -f -
apiVersion: v1
kind: Pod
metadata:
  name: failing-readiness
  namespace: troubleshoot-test
  labels:
    app: test
spec:
  containers:
  - name: app
    image: nginx:latest
    readinessProbe:
      httpGet:
        path: /nonexistent
        port: 80
      initialDelaySeconds: 5
      periodSeconds: 5
EOF

# 6. Working pod for comparison
cat <<EOF | kubectl apply -f -
apiVersion: v1
kind: Pod
metadata:
  name: healthy-pod
  namespace: troubleshoot-test
  labels:
    app: test
spec:
  containers:
  - name: nginx
    image: nginx:latest
    ports:
    - containerPort: 80
EOF

echo
echo "Test resources created in 'troubleshoot-test' namespace!"
echo
echo "Wait a few moments for pods to initialize, then try:"
echo
echo "1. Diagnose ImagePullBackOff:"
echo "   python troubleshooter.py --skill pod-diagnostics --pod bad-image-pod --namespace troubleshoot-test"
echo
echo "2. Analyze all pods in test namespace:"
echo "   python troubleshooter.py --skill pod-diagnostics --namespace troubleshoot-test"
echo
echo "3. Debug service with no endpoints:"
echo "   python troubleshooter.py --skill network-debug --service no-endpoints-service --namespace troubleshoot-test"
echo
echo "4. Check deployment with selector issues:"
echo "   python troubleshooter.py --skill deployment-check --deployment mismatched-selector --namespace troubleshoot-test"
echo
echo "5. View resources:"
echo "   kubectl get pods -n troubleshoot-test"
echo "   kubectl get all -n troubleshoot-test"
echo
echo "Clean up when done:"
echo "   kubectl delete namespace troubleshoot-test"
