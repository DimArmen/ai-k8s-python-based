# AI Kubernetes Troubleshooter - Quick Start Guide

## Learning Step-by-Step

### Step 1: Understanding the Architecture

The troubleshooter has three main components:

1. **Skills** (`skills/`): Specialized modules for different K8s issues
   - `pod_diagnostics.py`: Pod crashes, failures, status issues
   - `resource_analysis.py`: CPU/memory constraints
   - `network_debug.py`: Service connectivity, DNS
   - `deployment_check.py`: Rollout and deployment issues

2. **Collectors** (`collectors/`): Data gathering from K8s
   - `kubectl_collector.py`: Executes kubectl commands, parses output

3. **Main Script** (`troubleshooter.py`): CLI interface that:
   - Accepts user commands
   - Routes to appropriate skill
   - Sends data to Claude for AI analysis

### Step 2: How It Works

```
User Command → Skill Selection → Data Collection → AI Analysis → Results
```

**Example Flow:**
```bash
python troubleshooter.py --skill pod-diagnostics --pod my-pod
```

1. Script loads `PodDiagnosticsSkill`
2. Skill uses `KubectlCollector` to gather:
   - Pod details
   - Pod logs
   - Related events
   - Node status
3. Data + skill-specific prompt sent to Claude via `claude-cli`
4. Claude analyzes and returns diagnosis + recommendations

### Step 3: Installation

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install claude-cli (choose one)
npm install -g claude-cli
# or
pip install claude-cli

# Configure claude-cli with your API key
# Follow the setup instructions from the claude-cli tool
```

### Step 4: Prerequisites Check

```bash
# Run the examples script to check your setup
bash examples.sh
```

Should show:
- ✓ kubectl installed and configured
- ✓ claude-cli installed
- ✓ Python 3 available

### Step 5: Create Test Environment

```bash
# Create test resources with intentional issues
bash create-test-resources.sh

# Wait 30 seconds for resources to initialize
sleep 30

# View what was created
kubectl get all -n troubleshoot-test
```

### Step 6: Test Each Skill

#### Skill 1: Pod Diagnostics
```bash
# Diagnose a pod with image pull issues
python troubleshooter.py --skill pod-diagnostics \
  --pod bad-image-pod \
  --namespace troubleshoot-test

# Analyze all pods in namespace
python troubleshooter.py --skill pod-diagnostics \
  --namespace troubleshoot-test
```

**What to observe:**
- Data collected: pod status, events, logs
- AI identifies: ImagePullBackOff error
- Recommendations: Fix image tag, check registry

#### Skill 2: Resource Analysis
```bash
# Check resource usage and constraints
python troubleshooter.py --skill resource-analysis \
  --namespace troubleshoot-test
```

**What to observe:**
- Node resources, pod limits
- AI identifies: Memory constraints on some pods
- Recommendations: Adjust limits, consider scaling

#### Skill 3: Network Debug
```bash
# Debug service connectivity
python troubleshooter.py --skill network-debug \
  --service no-endpoints-service \
  --namespace troubleshoot-test
```

**What to observe:**
- Service config, endpoints (empty!)
- AI identifies: No pods match service selector
- Recommendations: Fix label selectors

#### Skill 4: Deployment Check
```bash
# Diagnose deployment issues
python troubleshooter.py --skill deployment-check \
  --deployment mismatched-selector \
  --namespace troubleshoot-test
```

**What to observe:**
- Deployment spec, ReplicaSet status
- AI identifies: Selector mismatch
- Recommendations: Fix matchLabels

### Step 7: Understanding the Code

#### Adding a New Skill

1. Create `skills/my_new_skill.py`:

```python
from .base_skill import BaseSkill
from collectors.kubectl_collector import KubectlCollector

class MyNewSkill(BaseSkill):
    def __init__(self):
        super().__init__(
            name="My Skill",
            description="What this skill does"
        )
        self.collector = KubectlCollector()
    
    def collect_data(self, namespace="default", **kwargs):
        # Gather K8s data
        return {
            "skill": "my-skill",
            "data": self.collector.get_something(namespace)
        }
    
    def get_prompt(self):
        # Instructions for Claude
        return "Analyze this K8s data and..."
```

2. Register in `troubleshooter.py`:

```python
from skills import my_new_skill

self.skills['my-skill'] = my_new_skill.MyNewSkill()
```

3. Add to CLI choices in `@click.option`

#### Extending Collectors

Add methods to `collectors/kubectl_collector.py`:

```python
def get_configmaps(self, namespace="default"):
    """Get ConfigMaps in namespace"""
    return self._run_kubectl_json(['get', 'configmaps', '-n', namespace])
```

### Step 8: Verbose Mode for Learning

Run with `--verbose` to see exactly what data is collected:

```bash
python troubleshooter.py --skill pod-diagnostics \
  --pod bad-image-pod \
  --namespace troubleshoot-test \
  --verbose
```

Shows:
- kubectl commands executed
- Raw JSON data collected
- Prompt sent to Claude
- Full AI response

### Step 9: Real-World Usage

Once comfortable with test scenarios, use on real clusters:

```bash
# Diagnose actual production issues
python troubleshooter.py --skill pod-diagnostics \
  --pod failing-app-xyz \
  --namespace production

# Analyze namespace resource usage
python troubleshooter.py --skill resource-analysis \
  --namespace production
```

### Step 10: Cleanup

```bash
# Remove test resources
kubectl delete namespace troubleshoot-test
```

## Common Issues & Solutions

**Issue:** "claude-cli not found"
- Solution: Install with `npm install -g claude-cli`

**Issue:** "kubectl: command not found"
- Solution: Install kubectl from kubernetes.io

**Issue:** "No data collected"
- Solution: Check kubectl is configured (`kubectl get nodes`)

**Issue:** Claude returns generic analysis
- Solution: Skills need more specific prompts in `get_prompt()` methods

## Next Learning Steps

1. **Modify prompts**: Edit `get_prompt()` to get better AI insights
2. **Add collectors**: Extend kubectl_collector.py with more K8s resources
3. **Create new skills**: Add skills for StatefulSets, Jobs, etc.
4. **Improve output**: Enhance Rich formatting in main script
5. **Add caching**: Cache kubectl results to avoid repeated calls
6. **Interactive mode**: Implement conversation-based troubleshooting

## Key Concepts Learned

✅ Modular skill-based architecture
✅ Kubernetes API interaction via kubectl
✅ AI integration for intelligent analysis
✅ Prompt engineering for domain expertise
✅ CLI tool development with Click
✅ Structured data collection and formatting
✅ Error handling and graceful degradation
