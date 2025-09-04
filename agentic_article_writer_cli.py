#!/usr/bin/env python3
"""
Agentic Article Writer - CLI Version
====================================

A clean, CLI-based multi-agent system for generating professional articles.
This version removes all Streamlit UI complexity and focuses on the core
multi-agent functionality.

Usage:
    python agentic_article_writer_cli.py
"""

import os
import sys
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Import core multi-agent components
from crew import create_agents, create_tasks, create_crew

# Simple session proxy for CLI (no Streamlit needed)
class CLISessionProxy:
    """Simple session proxy for CLI version."""
    
    def __init__(self):
        self.data = {}
    
    def get(self, key, default=None):
        return self.data.get(key, default)
    
    def update(self, key, value):
        self.data[key] = value
    
    def sync_to_session_state(self):
        pass  # No-op for CLI

# Load environment variables
load_dotenv()

class ArticleWriterCLI:
    """
    CLI-based Article Writer using multi-agent system.
    """
    
    def __init__(self):
        self.session_proxy = CLISessionProxy()
        self.crew_created = False
        self.crew = None

    def process_user_input(self, user_input: str) -> str:
        """
        Process user input through the multi-agent system.
        
        Args:
            user_input: User's message or requirements
            
        Returns:
            str: Agent response
        """
        if not self.crew_created:
            # First interaction - create and execute crew
            return self._create_and_execute_crew(user_input)
        else:
            # Ongoing conversation
            return self._handle_ongoing_conversation(user_input)
    
    def _create_and_execute_crew(self, user_input: str) -> str:
        """
        Create and execute the multi-agent crew for the first time.
        
        Args:
            user_input: Initial user requirements
            
        Returns:
            str: Generated article or response
        """
        try:
            print("\n🤖 Multi-agent team is working on your article...")
            print("   This may take a few minutes. Please wait...\n")
            
            # Create and execute the integrated crew directly
            response = self._create_and_execute_integrated_crew(user_input)
            self.crew_created = True
            
            return response
                
        except Exception as e:
            error_msg = f"Error during crew execution: {str(e)}"
            return error_msg
    
    def _create_and_execute_integrated_crew(self, user_message: str) -> str:
        """
        Create and execute the integrated crew for article generation.
        
        Args:
            user_message: The user's input message
            
        Returns:
            str: The crew's response
        """
        try:
            # Create agents and tasks using the user message as the initial prompt
            agents = create_agents()
            tasks = create_tasks(agents, user_message)
            
            # Create crew
            crew = create_crew(agents, tasks)
            
            # Execute the crew
            result = crew.kickoff()
            
            # Process the result
            if hasattr(result, 'raw') and result.raw:
                response = result.raw
            else:
                response = str(result)
            
            return response
            
        except Exception as e:
            error_msg = f"Error during crew execution: {str(e)}"
            return error_msg

    def _handle_ongoing_conversation(self, user_input: str) -> str:
        """
        Handle ongoing conversation after crew has been created.
        
        Args:
            user_input: User's follow-up message
            
        Returns:
            str: Agent response
        """
        # For now, provide a simple response for ongoing conversation
        # In a full implementation, this could involve the crew agents
        response = "I understand your follow-up. The multi-agent system has completed the initial article generation. For additional requests, please provide new requirements."
        return response
    
    def restart_application(self) -> str:
        """
        Restart the application by resetting crew state and session.
        
        Returns:
            str: Confirmation message
        """
        # Reset crew state
        self.crew_created = False
        self.crew = None
        
        # Reset session data
        self.session_proxy = CLISessionProxy()
        
        return "🔄 Application restarted! Ready to work on a new article. Please provide your requirements for the next article."
    
    def get_user_input(self) -> str:
        """
        Get user input for the CLI interface.

        Returns:
            str: User input or command
        """
        try:
            user_input = input("\n💬 Enter your message (or 'restart' for new article, 'quit' to exit): ").strip()
            
            # Check for quit command
            if user_input.lower() in ['quit', 'exit', 'q']:
                return 'QUIT_COMMAND'
            
            # Check for restart command
            if user_input.lower() in ['restart', 'new', 'reset']:
                return 'RESTART_COMMAND'
            
            return user_input
            
        except KeyboardInterrupt:
            print("\n\n👋 Input cancelled. Type 'quit' to exit or try again.")
            return 'QUIT_COMMAND'
        except EOFError:
            return 'QUIT_COMMAND'

    def run(self):
        """Run the CLI interface."""
        print("🚀 Agentic Article Writer - CLI Version")
        print("="*50)
        print("Generate professional articles through AI agent collaboration")
        print("Commands:")
        print("  • Type 'restart' to start working on a new article")
        print("  • Type 'quit' or 'exit' to stop")
        print("="*50)
        
        while True:
            try:
                # Get user input
                user_input = self.get_user_input()
                
                if user_input == 'QUIT_COMMAND':
                    print("\n👋 Goodbye! Thanks for using Agentic Article Writer.")
                    break
                
                elif user_input == 'RESTART_COMMAND':
                    print("\n" + self.restart_application())
                    continue
                    
                elif not user_input:
                    print("Please enter a message, type 'restart' for a new article, or 'quit' to exit.")
                    continue
                
                # Process input
                print("\n🤖 Processing your request...")
                response = self.process_user_input(user_input)
                
                # Display response
                print(f"\n🤖 Assistant:\n{response}")
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye! Thanks for using Agentic Article Writer.")
                break
            except Exception as e:
                print(f"\n❌ Error: {str(e)}")

def main():
    """Main entry point."""
    try:
        # Check environment
        required_env_vars = ['OPENAI_API_KEY', 'SERPER_API_KEY']
        missing_vars = [var for var in required_env_vars if not os.getenv(var)]
        
        if missing_vars:
            print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
            print("Please set these variables in your .env file or environment.")
            sys.exit(1)
        
        # Create and run CLI
        cli = ArticleWriterCLI()
        cli.run()
        
    except Exception as e:
        print(f"❌ Fatal error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()