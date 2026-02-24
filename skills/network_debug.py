"""
Network Debug Skill
Investigates networking and connectivity issues
"""

from .base_skill import BaseSkill
from collectors.kubectl_collector import KubectlCollector
from typing import Dict, Any


class NetworkDebugSkill(BaseSkill):
    """
    Debug networking issues:
    - Service connectivity problems
    - DNS resolution failures
    - Network policy violations  
    - Ingress/LoadBalancer issues
    - Pod-to-pod communication
    """
    
    def __init__(self):
        super().__init__(
            name="Network Debug",
            description="Investigate service connectivity and DNS issues"
        )
        self.collector = KubectlCollector()
    
    def collect_data(self, namespace: str = "default", service: str = None, **kwargs) -> Dict[str, Any]:
        """
        Collect network-related information
        
        Args:
            namespace: K8s namespace
            service: Specific service name (optional)
        
        Returns:
            Dictionary with services, endpoints, network policies, etc.
        """
        data = {
            "skill": "network-debug",
            "namespace": namespace,
            "target_service": service
        }
        
        # Get service information
        if service:
            data["service_details"] = self.collector.get_service_details(service, namespace)
            data["endpoints"] = self.collector.get_endpoints(service, namespace)
        else:
            data["all_services"] = self.collector.get_services(namespace)
            data["all_endpoints"] = self.collector.get_all_endpoints(namespace)
        
        # Get network policies
        data["network_policies"] = self.collector.get_network_policies(namespace)
        
        # Get ingress resources
        data["ingresses"] = self.collector.get_ingresses(namespace)
        
        # Get pods for network connectivity context
        data["pods"] = self.collector.get_pods(namespace)
        
        # Get DNS-related info (CoreDNS pods)
        data["coredns_pods"] = self.collector.get_pods("kube-system", label_selector="k8s-app=kube-dns")
        
        # Get relevant events
        data["network_events"] = self.collector.get_events(namespace)
        
        return data
    
    def get_prompt(self) -> str:
        """Generate network debugging specific prompt"""
        return """
Focus on networking and connectivity issues. Analyze:

1. **Service Configuration**: Check service types, ports, selectors, and target ports
2. **Endpoints**: Verify that services have backing pods (endpoints exist)
3. **DNS Resolution**: Check if CoreDNS is running and healthy
4. **Network Policies**: Identify policies that might be blocking traffic
5. **Pod Selectors**: Ensure service selectors match pod labels
6. **Port Mismatches**: Look for containerPort vs targetPort vs port mismatches
7. **Ingress Config**: Validate ingress rules, paths, and backend services
8. **Service Discovery**: Check if services are discoverable within the cluster

Provide specific networking troubleshooting commands and fixes.
"""
