"""
Pod Diagnostics Skill
Analyzes pod failures, crashes, and status issues
"""

from .base_skill import BaseSkill
from collectors.kubectl_collector import KubectlCollector
from typing import Dict, Any


class PodDiagnosticsSkill(BaseSkill):
    """
    Diagnose pod-related issues:
    - CrashLoopBackOff
    - ImagePullBackOff
    - Pending status
    - OOMKilled
    - Container failures
    """
    
    def __init__(self):
        super().__init__(
            name="Pod Diagnostics",
            description="Diagnose pod failures, crashes, and status issues"
        )
        self.collector = KubectlCollector()
    
    def collect_data(self, namespace: str = "default", pod: str = None, **kwargs) -> Dict[str, Any]:
        """
        Collect pod-related information
        
        Args:
            namespace: K8s namespace
            pod: Specific pod name (optional, collects all if not specified)
        
        Returns:
            Dictionary with pod data, events, logs, etc.
        """
        data = {
            "skill": "pod-diagnostics",
            "namespace": namespace,
            "target_pod": pod
        }
        
        # Get pod information
        if pod:
            data["pod_details"] = self.collector.get_pod_details(pod, namespace)
            data["pod_logs"] = self.collector.get_pod_logs(pod, namespace, tail=100)
            data["pod_events"] = self.collector.get_events(namespace, field_selector=f"involvedObject.name={pod}")
        else:
            data["all_pods"] = self.collector.get_pods(namespace)
            data["recent_events"] = self.collector.get_events(namespace)
        
        # Get node information for context
        data["nodes_status"] = self.collector.get_nodes()
        
        return data
    
    def get_prompt(self) -> str:
        """Generate pod diagnostics specific prompt"""
        return """
Focus on pod-level issues. Analyze:

1. **Pod Status**: Check for CrashLoopBackOff, ImagePullBackOff, Pending, Error states
2. **Container Status**: Examine restart counts, exit codes, and reasons
3. **Events**: Look for warning or error events related to the pod
4. **Logs**: Identify errors, exceptions, or abnormal patterns in recent logs
5. **Resource Requests/Limits**: Check if resource constraints are causing issues
6. **Image Issues**: Verify image names, tags, and pull policies
7. **Node Conditions**: Ensure the node has capacity and is healthy

Provide specific kubectl commands that can help resolve the issue.
"""
