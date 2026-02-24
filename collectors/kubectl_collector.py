"""
Kubectl Collector
Gathers Kubernetes cluster data using kubectl commands
"""

import subprocess
import json
import yaml
from typing import Dict, Any, Optional, List


class KubectlCollector:
    """
    Collects Kubernetes data by executing kubectl commands
    
    All methods return parsed data (dict/list) or None on error
    """
    
    def __init__(self):
        self.kubectl_available = self._check_kubectl()
    
    def _check_kubectl(self) -> bool:
        """Check if kubectl is available and configured"""
        try:
            result = subprocess.run(
                ['kubectl', 'version', '--client', '--short'],
                capture_output=True,
                timeout=5
            )
            return result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False
    
    def _run_kubectl(self, args: List[str], timeout: int = 30) -> Optional[str]:
        """
        Execute kubectl command
        
        Args:
            args: List of kubectl arguments
            timeout: Command timeout in seconds
        
        Returns:
            Command output as string, or None on error
        """
        if not self.kubectl_available:
            return None
        
        try:
            result = subprocess.run(
                ['kubectl'] + args,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            if result.returncode == 0:
                return result.stdout
            else:
                return None
        
        except (subprocess.TimeoutExpired, Exception):
            return None
    
    def _run_kubectl_json(self, args: List[str]) -> Optional[Dict]:
        """Run kubectl command and parse JSON output"""
        output = self._run_kubectl(args + ['-o', 'json'])
        if output:
            try:
                return json.loads(output)
            except json.JSONDecodeError:
                return None
        return None
    
    # ===== POD METHODS =====
    
    def get_pods(self, namespace: str = "default", 
                 label_selector: str = None,
                 deployment: str = None,
                 show_resources: bool = False) -> Optional[Dict]:
        """Get pods in namespace"""
        args = ['get', 'pods', '-n', namespace]
        
        if label_selector:
            args.extend(['-l', label_selector])
        elif deployment:
            args.extend(['-l', f'app={deployment}'])
        
        return self._run_kubectl_json(args)
    
    def get_pod_details(self, pod: str, namespace: str = "default") -> Optional[Dict]:
        """Get detailed information about a specific pod"""
        return self._run_kubectl_json(['get', 'pod', pod, '-n', namespace])
    
    def get_pod_logs(self, pod: str, namespace: str = "default", 
                     tail: int = 100, previous: bool = False) -> Optional[str]:
        """Get logs from a pod"""
        args = ['logs', pod, '-n', namespace, f'--tail={tail}']
        if previous:
            args.append('--previous')
        
        return self._run_kubectl(args)
    
    # ===== NODE METHODS =====
    
    def get_nodes(self) -> Optional[Dict]:
        """Get all nodes in the cluster"""
        return self._run_kubectl_json(['get', 'nodes'])
    
    def get_node_details(self, node: str) -> Optional[Dict]:
        """Get detailed information about a specific node"""
        return self._run_kubectl_json(['get', 'node', node])
    
    # ===== SERVICE METHODS =====
    
    def get_services(self, namespace: str = "default") -> Optional[Dict]:
        """Get services in namespace"""
        return self._run_kubectl_json(['get', 'services', '-n', namespace])
    
    def get_service_details(self, service: str, namespace: str = "default") -> Optional[Dict]:
        """Get detailed service information"""
        return self._run_kubectl_json(['get', 'service', service, '-n', namespace])
    
    def get_endpoints(self, service: str, namespace: str = "default") -> Optional[Dict]:
        """Get endpoints for a service"""
        return self._run_kubectl_json(['get', 'endpoints', service, '-n', namespace])
    
    def get_all_endpoints(self, namespace: str = "default") -> Optional[Dict]:
        """Get all endpoints in namespace"""
        return self._run_kubectl_json(['get', 'endpoints', '-n', namespace])
    
    # ===== DEPLOYMENT METHODS =====
    
    def get_deployments(self, namespace: str = "default") -> Optional[Dict]:
        """Get deployments in namespace"""
        return self._run_kubectl_json(['get', 'deployments', '-n', namespace])
    
    def get_deployment_details(self, deployment: str, namespace: str = "default") -> Optional[Dict]:
        """Get detailed deployment information"""
        return self._run_kubectl_json(['get', 'deployment', deployment, '-n', namespace])
    
    def get_rollout_status(self, deployment: str, namespace: str = "default") -> Optional[str]:
        """Get rollout status for a deployment"""
        return self._run_kubectl(['rollout', 'status', f'deployment/{deployment}', '-n', namespace])
    
    def get_replicasets(self, namespace: str = "default", deployment: str = None) -> Optional[Dict]:
        """Get ReplicaSets in namespace"""
        args = ['get', 'replicasets', '-n', namespace]
        if deployment:
            args.extend(['-l', f'app={deployment}'])
        
        return self._run_kubectl_json(args)
    
    # ===== EVENT METHODS =====
    
    def get_events(self, namespace: str = "default", 
                   field_selector: str = None) -> Optional[Dict]:
        """Get events in namespace"""
        args = ['get', 'events', '-n', namespace, '--sort-by=.lastTimestamp']
        
        if field_selector:
            args.extend(['--field-selector', field_selector])
        
        return self._run_kubectl_json(args)
    
    # ===== RESOURCE QUOTA & LIMITS =====
    
    def get_resource_quotas(self, namespace: str = "default") -> Optional[Dict]:
        """Get resource quotas in namespace"""
        return self._run_kubectl_json(['get', 'resourcequotas', '-n', namespace])
    
    def get_limit_ranges(self, namespace: str = "default") -> Optional[Dict]:
        """Get limit ranges in namespace"""
        return self._run_kubectl_json(['get', 'limitranges', '-n', namespace])
    
    # ===== METRICS (requires metrics-server) =====
    
    def get_top_nodes(self) -> Optional[str]:
        """Get node resource usage (requires metrics-server)"""
        # Returns plain text as it's more readable than JSON
        return self._run_kubectl(['top', 'nodes'])
    
    def get_top_pods(self, namespace: str = "default") -> Optional[str]:
        """Get pod resource usage (requires metrics-server)"""
        return self._run_kubectl(['top', 'pods', '-n', namespace])
    
    # ===== NETWORK =====
    
    def get_network_policies(self, namespace: str = "default") -> Optional[Dict]:
        """Get NetworkPolicies in namespace"""
        return self._run_kubectl_json(['get', 'networkpolicies', '-n', namespace])
    
    def get_ingresses(self, namespace: str = "default") -> Optional[Dict]:
        """Get Ingress resources in namespace"""
        return self._run_kubectl_json(['get', 'ingresses', '-n', namespace])
    
    # ===== UTILITY METHODS =====
    
    def describe_resource(self, resource_type: str, resource_name: str, 
                         namespace: str = "default") -> Optional[str]:
        """Get detailed description of any resource"""
        if namespace:
            return self._run_kubectl(['describe', resource_type, resource_name, '-n', namespace])
        else:
            return self._run_kubectl(['describe', resource_type, resource_name])
    
    def get_yaml(self, resource_type: str, resource_name: str,
                namespace: str = "default") -> Optional[Dict]:
        """Get resource YAML configuration"""
        args = ['get', resource_type, resource_name, '-n', namespace, '-o', 'yaml']
        output = self._run_kubectl(args)
        
        if output:
            try:
                return yaml.safe_load(output)
            except yaml.YAMLError:
                return None
        return None
