"""
Base class for all troubleshooting skills
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseSkill(ABC):
    """
    Abstract base class for troubleshooting skills
    
    Each skill implements:
    - Data collection from K8s
    - Prompt generation for Claude
    - Skill-specific logic
    """
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    @abstractmethod
    def collect_data(self, namespace: str = "default", **kwargs) -> Dict[str, Any]:
        """
        Collect relevant K8s data for this skill
        
        Args:
            namespace: K8s namespace to query
            **kwargs: Skill-specific parameters
        
        Returns:
            Dictionary containing collected K8s data
        """
        pass
    
    @abstractmethod
    def get_prompt(self) -> str:
        """
        Generate skill-specific prompt for Claude
        
        Returns:
            Prompt string with instructions for this skill
        """
        pass
    
    def validate_requirements(self) -> bool:
        """
        Validate that required tools and permissions exist
        
        Returns:
            True if requirements are met
        """
        # Default implementation - can be overridden
        return True
