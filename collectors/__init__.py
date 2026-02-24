"""
Collectors package for gathering K8s data
"""

from .kubectl_collector import KubectlCollector

__all__ = ['KubectlCollector']
