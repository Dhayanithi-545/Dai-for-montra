"""Utility functions for loading and formatting prompts."""

from pathlib import Path
from string import Template


PROMPTS_DIR = Path(__file__).resolve().parents[1] / "prompts"


def load_prompt(filename: str, **kwargs) -> str:
    """Load a prompt file and optionally substitute variables.
    
    Args:
        filename: Name of the prompt file in app/prompts/
        **kwargs: Variable substitutions using string.Template format
        
    Returns:
        The prompt content with substitutions applied
    """
    prompt_path = PROMPTS_DIR / filename
    
    if not prompt_path.exists():
        raise FileNotFoundError(f"Prompt file not found: {filename}")
    
    with open(prompt_path, "r") as f:
        content = f.read()
    
    if kwargs:
        template = Template(content)
        content = template.substitute(**kwargs)
    
    return content
