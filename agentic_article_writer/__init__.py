"""
Agentic Article Writer - Multi-agent article generation system using CrewAI
"""

from .crew import crew
from .main import run

__version__ = "1.0.0"
__all__ = ["crew", "run"]
