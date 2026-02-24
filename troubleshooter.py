#!/usr/bin/env python3
"""
AI Kubernetes Troubleshoot Analyzer
Main CLI entry point
"""

import click
import sys
import subprocess
import json
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from pathlib import Path

console = Console()


class K8sTroubleshooter:
    """Main troubleshooter class that orchestrates skill execution"""
    
    def __init__(self, namespace="default", verbose=False):
        self.namespace = namespace
        self.verbose = verbose
        self.skills = {}
        self._load_skills()
    
    def _load_skills(self):
        """Dynamically load available skills"""
        try:
            from skills import pod_diagnostics, resource_analysis, network_debug, deployment_check
            
            self.skills = {
                'pod-diagnostics': pod_diagnostics.PodDiagnosticsSkill(),
                'resource-analysis': resource_analysis.ResourceAnalysisSkill(),
                'network-debug': network_debug.NetworkDebugSkill(),
                'deployment-check': deployment_check.DeploymentCheckSkill(),
            }
        except ImportError as e:
            if self.verbose:
                console.print(f"[yellow]Warning: Could not load all skills: {e}[/yellow]")
    
    def list_skills(self):
        """List all available troubleshooting skills"""
        console.print("\n[bold cyan]Available Troubleshooting Skills:[/bold cyan]\n")
        
        for name, skill in self.skills.items():
            console.print(f"  [green]●[/green] {name:20s} - {skill.description}")
        
        console.print()
    
    def analyze_with_claude(self, context_data, skill_prompt):
        """
        Send data to Claude via claude-cli for analysis
        
        Args:
            context_data: Dictionary of K8s data to analyze
            skill_prompt: Specific prompt for the troubleshooting skill
        
        Returns:
            Claude's analysis response
        """
        # Prepare the full prompt
        full_prompt = f"""You are a Kubernetes troubleshooting expert. Analyze the following data and provide actionable insights.

{skill_prompt}

Kubernetes Data:
{json.dumps(context_data, indent=2)}

Please provide:
1. Root cause analysis
2. Step-by-step troubleshooting recommendations
3. Potential fixes or workarounds
4. Prevention strategies for the future

Be specific and actionable."""

        if self.verbose:
            console.print("[dim]Sending data to Claude...[/dim]")
        
        try:
            # Call claude-cli with the prompt
            # Using echo to pipe the prompt to claude
            result = subprocess.run(
                ['claude', '-'],
                input=full_prompt,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode != 0:
                console.print(f"[red]Error calling claude-cli: {result.stderr}[/red]")
                return None
            
            return result.stdout.strip()
        
        except FileNotFoundError:
            console.print("[red]Error: claude-cli not found. Please install it first:[/red]")
            console.print("  npm install -g claude-cli")
            console.print("  or: pip install claude-cli")
            return None
        
        except subprocess.TimeoutExpired:
            console.print("[red]Error: Claude request timed out[/red]")
            return None
        
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            return None
    
    def run_skill(self, skill_name, **kwargs):
        """
        Execute a specific troubleshooting skill
        
        Args:
            skill_name: Name of the skill to run
            **kwargs: Additional arguments for the skill
        """
        if skill_name not in self.skills:
            console.print(f"[red]Error: Unknown skill '{skill_name}'[/red]")
            console.print("\nAvailable skills:")
            self.list_skills()
            return False
        
        skill = self.skills[skill_name]
        
        console.print(Panel(
            f"[bold cyan]{skill.name}[/bold cyan]\n{skill.description}",
            title="🔍 Running Skill"
        ))
        
        # Collect K8s data using the skill's collector
        with console.status("[bold green]Collecting Kubernetes data..."):
            context_data = skill.collect_data(namespace=self.namespace, **kwargs)
        
        if not context_data:
            console.print("[yellow]No data collected. Check your kubectl access.[/yellow]")
            return False
        
        if self.verbose:
            console.print("\n[dim]Collected data:[/dim]")
            console.print(json.dumps(context_data, indent=2))
        
        # Get skill-specific prompt
        skill_prompt = skill.get_prompt()
        
        # Analyze with Claude
        with console.status("[bold green]Analyzing with Claude AI..."):
            analysis = self.analyze_with_claude(context_data, skill_prompt)
        
        if analysis:
            console.print("\n")
            console.print(Panel(
                Markdown(analysis),
                title="🤖 AI Analysis",
                border_style="green"
            ))
            return True
        
        return False


@click.command()
@click.option('--skill', '-s', 
              type=click.Choice(['pod-diagnostics', 'resource-analysis', 'network-debug', 'deployment-check']),
              help='Troubleshooting skill to use')
@click.option('--namespace', '-n', default='default',
              help='Kubernetes namespace (default: default)')
@click.option('--pod', '-p',
              help='Specific pod name to analyze')
@click.option('--deployment', '-d',
              help='Specific deployment name to analyze')
@click.option('--service',
              help='Specific service name to analyze')
@click.option('--list-skills', '-l', is_flag=True,
              help='List all available skills')
@click.option('--verbose', '-v', is_flag=True,
              help='Enable verbose output')
@click.option('--interactive', '-i', is_flag=True,
              help='Start interactive troubleshooting session')
def main(skill, namespace, pod, deployment, service, list_skills, verbose, interactive):
    """
    AI-powered Kubernetes troubleshooting tool using Claude
    
    Examples:
        troubleshooter.py --skill pod-diagnostics --pod my-pod
        troubleshooter.py --skill resource-analysis --namespace production
        troubleshooter.py --list-skills
    """
    console.print("\n[bold blue]🤖 AI Kubernetes Troubleshoot Analyzer[/bold blue]\n")
    
    troubleshooter = K8sTroubleshooter(namespace=namespace, verbose=verbose)
    
    # List skills and exit
    if list_skills:
        troubleshooter.list_skills()
        return
    
    # Interactive mode
    if interactive:
        console.print("[yellow]Interactive mode coming soon![/yellow]")
        return
    
    # Run specific skill
    if skill:
        kwargs = {}
        if pod:
            kwargs['pod'] = pod
        if deployment:
            kwargs['deployment'] = deployment
        if service:
            kwargs['service'] = service
        
        success = troubleshooter.run_skill(skill, **kwargs)
        sys.exit(0 if success else 1)
    
    # No action specified
    else:
        console.print("[yellow]Please specify a skill to run or use --list-skills[/yellow]")
        console.print("\nTry: [cyan]python troubleshooter.py --help[/cyan]")


if __name__ == '__main__':
    main()
