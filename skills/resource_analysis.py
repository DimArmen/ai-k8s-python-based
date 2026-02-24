"""
Resource Analysis Skill
Analyzes CPU and memory constraints
"""

from .base_skill import BaseSkill
from collectors.kubectl_collector import KubectlCollector
from typing import Dict, Any


class ResourceAnalysisSkill(BaseSkill):
    """
    Analyze resource-related issues:
    - CPU throttling
    - Memory pressure
    - OOMKilled pods
    - Resource quota violations
    - Node resource exhaustion
    """
    
    def __init__(self):
        super().__init__(
            name="Resource Analysis",
            description="Analyze CPU/memory constraints and resource limits"
        )
        self.collector = KubectlCollector()
    
    def collect_data(self, namespace: str = "default", **kwargs) -> Dict[str, Any]:
        """
        Collect resource utilization and quota information
        
        Args:
            namespace: K8s namespace
        
        Returns:
            Dictionary with resource metrics, quotas, and limits
        """
        data = {
            "skill": "resource-analysis",
            "namespace": namespace
        }
        
        # Get resource usage
        data["node_resources"] = self.collector.get_nodes()
        data["pod_resources"] = self.collector.get_pods(namespace, show_resources=True)
        
        # Get resource quotas and limits
        data["resource_quotas"] = self.collector.get_resource_quotas(namespace)
        data["limit_ranges"] = self.collector.get_limit_ranges(namespace)
        
        # Get top nodes and pods if metrics-server is available
        data["top_nodes"] = self.collector.get_top_nodes()
        data["top_pods"] = self.collector.get_top_pods(namespace)
        
        # Get events related to resource issues
        data["resource_events"] = self.collector.get_events(
            namespace, 
            field_selector="reason=FailedScheduling,reason=Evicted,reason=OOMKilling"
        )
        
        return data
    
    def get_prompt(self) -> str:
        """Generate resource analysis specific prompt"""
        return """
Focus on resource constraints and capacity issues. Analyze:

1. **Node Resources**: Check available CPU, memory, and disk on nodes
2. **Pod Resource Requests/Limits**: Identify over-provisioned or under-provisioned pods
3. **Resource Quotas**: Check if namespace quotas are being exceeded
4. **Resource Pressure**: Look for memory pressure, disk pressure on nodes
5. **OOM Events**: Identify pods killed due to out-of-memory
6. **CPU Throttling**: Check if pods are being throttled due to CPU limits
7. **Scheduling Issues**: Find pods that can't be scheduled due to resource constraints

Recommend optimal resource configurations and scaling strategies.
"""
