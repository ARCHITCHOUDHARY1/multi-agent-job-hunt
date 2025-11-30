"""Environment file validation for security."""
import os
from pathlib import Path
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)

# Required environment variables
REQUIRED_ENV_VARS = [
    "SECRET_KEY",
    "GROQ_API_KEY",
]

# Sensitive keys that should not have default/weak values
SENSITIVE_KEYS = {
    "SECRET_KEY": ["dev-secret-key-change-in-production", "change-me", "secret", "password", "123456"],
    "GROQ_API_KEY": ["", "your-api-key-here", "change-me"],
}

# Optional but recommended keys
RECOMMENDED_ENV_VARS = [
    "SERPAPI_KEY",
    "LANGCHAIN_API_KEY",
    "REDIS_URL",
]


def validate_env_file(env_path: Path = None) -> Tuple[bool, List[str]]:
    """
    Validate .env file exists and contains required variables.
    
    Returns:
        Tuple of (is_valid, list_of_issues)
    """
    issues = []
    
    # Default to .env in project root
    if env_path is None:
        env_path = Path(".env")
    
    # Check if .env file exists
    if not env_path.exists():
        issues.append("❌ .env file not found. Copy .env.example to .env")
        return False, issues
    
    # Read .env file
    try:
        env_vars = {}
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip().strip('"').strip("'")
    except Exception as e:
        issues.append(f"❌ Error reading .env file: {e}")
        return False, issues
    
    # Check required variables
    for var in REQUIRED_ENV_VARS:
        if var not in env_vars:
            issues.append(f"❌ Missing required variable: {var}")
        elif not env_vars[var]:
            issues.append(f"⚠️  Required variable is empty: {var}")
    
    # Check for weak/default sensitive values
    for key, weak_values in SENSITIVE_KEYS.items():
        if key in env_vars:
            value = env_vars[key].lower()
            if value in [v.lower() for v in weak_values]:
                issues.append(f"🔒 SECURITY RISK: {key} has default/weak value. Change it immediately!")
    
    # Check recommended variables
    missing_recommended = [var for var in RECOMMENDED_ENV_VARS if var not in env_vars or not env_vars[var]]
    if missing_recommended:
        issues.append(f"ℹ️  Recommended variables missing: {', '.join(missing_recommended)}")
    
    # Check SECRET_KEY length
    if "SECRET_KEY" in env_vars and len(env_vars["SECRET_KEY"]) < 32:
        issues.append("🔒 SECRET_KEY should be at least 32 characters long")
    
    is_valid = not any(issue.startswith("❌") for issue in issues)
    
    return is_valid, issues


def check_required_keys() -> Dict[str, bool]:
    """
    Check which required environment variables are set.
    
    Returns:
        Dictionary mapping variable names to whether they are set
    """
    status = {}
    
    for var in REQUIRED_ENV_VARS:
        value = os.getenv(var)
        status[var] = bool(value and value.strip())
    
    return status


def validate_on_startup() -> None:
    """
    Validate environment on application startup.
    Raises exception if critical issues found.
    """
    logger.info("🔍 Validating environment configuration...")
    
    is_valid, issues = validate_env_file()
    
    # Log all issues
    for issue in issues:
        if issue.startswith("❌"):
            logger.error(issue)
        elif issue.startswith("🔒"):
            logger.critical(issue)
        elif issue.startswith("⚠️"):
            logger.warning(issue)
        else:
            logger.info(issue)
    
    # Check for critical issues
    critical_issues = [i for i in issues if i.startswith("❌") or i.startswith("🔒")]
    
    if critical_issues:
        error_msg = "\n".join(critical_issues)
        logger.critical("❌ CRITICAL: Environment validation failed!")
        raise RuntimeError(
            f"Environment validation failed:\n{error_msg}\n\n"
            "Please fix these issues before starting the application."
        )
    
    if is_valid:
        logger.info("✅ Environment validation passed")
    else:
        logger.warning("⚠️  Environment validation passed with warnings")


def create_env_example():
    """Create .env.example file with template."""
    env_example_content = """# Multi-Agent Job Hunt System - Environment Variables

# =============================================================================
# SECURITY - REQUIRED
# =============================================================================
# Generate a strong secret key (at least 32 characters)
# Example: python -c "import secrets; print(secrets.token_urlsafe(32))"
SECRET_KEY=your-secret-key-here-change-this-immediately

# =============================================================================
# AI PROVIDERS - FREE API KEYS
# =============================================================================
# Groq - REQUIRED (Free tier: 30 requests/minute)
# Get your key at: https://console.groq.com/keys
GROQ_API_KEY=your-groq-api-key-here

# Together AI - Optional (Free tier available)
TOGETHER_API_KEY=

# HuggingFace - Optional (Free tier available)
HUGGINGFACE_API_KEY=

# =============================================================================
# JOB SEARCH - RECOMMENDED
# =============================================================================
# SerpAPI - For real job data (Free tier: 100 searches/month)
# Get your key at: https://serpapi.com/manage-api-key
SERPAPI_KEY=

# =============================================================================
# MONITORING - OPTIONAL
# =============================================================================
# LangSmith - For AI agent monitoring (Free tier available)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=
LANGCHAIN_PROJECT=job-hunt-system

# =============================================================================
# DATABASE - OPTIONAL
# =============================================================================
# ChromaDB persist directory
CHROMA_PERSIST_DIRECTORY=./chroma_db

# Redis - For background task processing (default: localhost)
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# =============================================================================
# API CONFIGURATION
# =============================================================================
API_HOST=0.0.0.0
API_PORT=8000

# CORS - Allowed domains (comma-separated)
# Use * for development, specific domains for production
CORS_ORIGINS=http://localhost:3000,http://localhost:7860,http://localhost:8000

# =============================================================================
# UI CONFIGURATION
# =============================================================================
GRADIO_SERVER_NAME=0.0.0.0
GRADIO_SERVER_PORT=7860
"""
    
    env_example_path = Path(".env.example")
    with open(env_example_path, 'w') as f:
        f.write(env_example_content)
    
    logger.info(f"✅ Created {env_example_path}")
