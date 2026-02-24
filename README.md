# AI Kubernetes Troubleshoot Analyzer

An AI-powered Kubernetes troubleshooting tool that uses Claude (via claude-cli) to analyze and diagnose cluster issues.

## Overview

This tool collects Kubernetes cluster information and uses Claude AI to:
- Diagnose pod failures and crashes
- Analyze resource constraints (CPU, memory)
- Troubleshoot networking issues
- Investigate deployment problems
- Review configuration issues

## Architecture

```
ai-k8s-troubleshoot/
├── troubleshooter.py       # Main CLI tool
├── skills/                 # Troubleshooting skill modules
│   ├── __init__.py
│   ├── pod_diagnostics.py
│   ├── resource_analysis.py
│   ├── network_debug.py
│   └── deployment_check.py
├── collectors/             # K8s data collection utilities
│   ├── __init__.py
│   └── kubectl_collector.py
└── prompts/               # Claude prompt templates
    └── system_prompts.py
```

## Prerequisites

- Python 3.8+
- kubectl configured with access to a Kubernetes cluster
- claude-cli installed and configured
  ```bash
  # Install claude-cli
  npm install -g claude-cli
  # Or: pip install claude-cli
  ```

## Installation

```bash
# Clone or navigate to this directory
cd ai-k8s-troubleshoot

# Install Python dependencies
pip install -r requirements.txt
```

## Usage

### Basic Troubleshooting
```bash
# Analyze a failing pod
python troubleshooter.py --skill pod-diagnostics --pod my-pod --namespace default

# Check resource issues
python troubleshooter.py --skill resource-analysis --namespace production

# Network debugging
python troubleshooter.py --skill network-debug --service my-service
```

### Interactive Mode
```bash
# Start interactive troubleshooting session
python troubleshooter.py --interactive
```

## Skills

Each skill is a specialized troubleshooting module:

1. **pod-diagnostics**: Analyzes pod failures, crashes, and status issues
2. **resource-analysis**: Checks CPU/memory constraints and limits
3. **network-debug**: Investigates service connectivity and DNS issues
4. **deployment-check**: Reviews deployment configurations and rollout status

## How It Works

1. **Collect**: Gathers relevant K8s data using kubectl
2. **Analyze**: Sends data to Claude via claude-cli with specialized prompts
3. **Report**: Returns AI-generated diagnosis and recommendations

## Learning Objectives

This project demonstrates:
- Integration with Claude AI for intelligent analysis
- Modular skill-based architecture
- Kubernetes API interaction via kubectl
- CLI tool development in Python
- Prompt engineering for specific domains

## License

Educational/Learning Project
