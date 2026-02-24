#!/bin/bash
# Example usage scenarios for the AI K8s Troubleshooter

# Make the main script executable
chmod +x troubleshooter.py

echo "=== AI Kubernetes Troubleshooter - Examples ==="
echo

# Example 1: List available skills
echo "1. List all available troubleshooting skills:"
echo "   python troubleshooter.py --list-skills"
echo

# Example 2: Diagnose a specific pod
echo "2. Diagnose a failing pod:"
echo "   python troubleshooter.py --skill pod-diagnostics --pod my-failing-pod --namespace default"
echo

# Example 3: Analyze resources in a namespace
echo "3. Analyze resource usage in production namespace:"
echo "   python troubleshooter.py --skill resource-analysis --namespace production"
echo

# Example 4: Debug a service
echo "4. Debug network/service connectivity:"
echo "   python troubleshooter.py --skill network-debug --service my-service --namespace default"
echo

# Example 5: Check deployment status
echo "5. Check deployment rollout issues:"
echo "   python troubleshooter.py --skill deployment-check --deployment my-app --namespace default"
echo

# Example 6: Verbose mode
echo "6. Run with verbose output to see data being collected:"
echo "   python troubleshooter.py --skill pod-diagnostics --pod my-pod --verbose"
echo

# Example 7: Check all pods in a namespace
echo "7. Analyze all pods in a namespace (no specific pod):"
echo "   python troubleshooter.py --skill pod-diagnostics --namespace default"
echo

echo "=== Prerequisites Check ==="
echo

# Check kubectl
if command -v kubectl &> /dev/null; then
    echo "✓ kubectl is installed"
    kubectl version --client --short 2>/dev/null || echo "  (kubectl found but may need configuration)"
else
    echo "✗ kubectl is NOT installed"
    echo "  Install: https://kubernetes.io/docs/tasks/tools/"
fi

# Check claude-cli
if command -v claude &> /dev/null; then
    echo "✓ claude-cli is installed"
else
    echo "✗ claude-cli is NOT installed"
    echo "  Install: npm install -g claude-cli"
    echo "  Then configure with your API key"
fi

# Check Python
if command -v python3 &> /dev/null; then
    echo "✓ Python 3 is installed ($(python3 --version))"
else
    echo "✗ Python 3 is NOT installed"
fi

echo
echo "=== Next Steps ==="
echo "1. Install dependencies: pip install -r requirements.txt"
echo "2. Ensure kubectl is configured with a cluster"
echo "3. Install and configure claude-cli"
echo "4. Try: python troubleshooter.py --list-skills"
