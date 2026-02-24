"""
Deployment Check Skill
Reviews deployment configurations and rollout status
"""

from .base_skill import BaseSkill
from collectors.kubectl_collector import KubectlCollector
from typing import Dict, Any


class DeploymentCheckSkill(BaseSkill):
    """
    Check deployment issues:
    - Failed rollouts
    - Replica count mismatches
    - Update strategy problems
    - Readiness/liveness probe failures
    - Configuration errors
    """
    
    def __init__(self):
        super().__init__(
            name="Deployment Check",
            description="Review deployment configurations and rollout status"
        )
        self.collector = KubectlCollector()
    
    def collect_data(self, namespace: str = "default", deployment: str = None, **kwargs) -> Dict[str, Any]:
        """
        Collect deployment-related information
        
        Args:
            namespace: K8s namespace
            deployment: Specific deployment name (optional)
        
        Returns:
            Dictionary with deployment config, rollout status, ReplicaSets, etc.
        """
        data = {
            "skill": "deployment-check",
            "namespace": namespace,
            "target_deployment": deployment
        }
        
        # Get deployment information
        if deployment:
            data["deployment_details"] = self.collector.get_deployment_details(deployment, namespace)
            data["rollout_status"] = self.collector.get_rollout_status(deployment, namespace)
            data["replicasets"] = self.collector.get_replicasets(namespace, deployment=deployment)
            data["deployment_pods"] = self.collector.get_pods(namespace, deployment=deployment)
        else:
            data["all_deployments"] = self.collector.get_deployments(namespace)
            data["all_replicasets"] = self.collector.get_replicasets(namespace)
        
        # Get events related to deployments
        data["deployment_events"] = self.collector.get_events(
            namespace,
            field_selector="involvedObject.kind=Deployment"
        )
        
        return data
    
    def get_prompt(self) -> str:
        """Generate deployment check specific prompt"""
        return """
Focus on deployment and rollout issues. Analyze:

1. **Rollout Status**: Check if deployments are progressing or stuck
2. **Replica Status**: Verify desired vs available vs ready replicas
3. **ReplicaSets**: Examine old and new ReplicaSets during updates
4. **Update Strategy**: Review RollingUpdate vs Recreate settings
5. **Readiness Probes**: Check if probes are causing rollout failures
6. **Image Updates**: Verify image pull and version changes
7. **Resource Constraints**: See if resource limits are preventing scaling
8. **Pod Template**: Review spec changes that triggered rollouts

Provide recommendations for successful deployments and rollbacks if needed.
"""
