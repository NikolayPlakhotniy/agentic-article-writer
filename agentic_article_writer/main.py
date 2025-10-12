#!/usr/bin/env python3
"""
Agentic Article Writer - Main Entry Point
=========================================

Main entry point for the CrewAI CLI commands.
This file enables the use of `crewai chat` and `crewai run` commands.
"""

from .crew import crew

def run():
    """Main entry point for CrewAI CLI commands
    
    Usage with crewai CLI:
        crewai chat  # Interactive mode - prompts for user_prompt
        crewai run   # Batch mode - reads from config or args
    
    The crew expects a 'user_prompt' input that will be passed to all tasks.
    """
    return crew

if __name__ == "__main__":
    run()
