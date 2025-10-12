./#!/bin/bash

# Agentic Article Writer - All-in-One Startup Script
# =================================================
# This script handles complete setup and startup of the application
# Run with: ./start_app.sh

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${PURPLE}================================${NC}"
    echo -e "${PURPLE}$1${NC}"
    echo -e "${PURPLE}================================${NC}"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check if file exists
file_exists() {
    [ -f "$1" ]
}

# Function to create .env file template
create_env_template() {
    print_status "Setting up environment configuration..."
    
    if [ -f ".env" ]; then
        print_warning ".env file already exists, keeping existing configuration"
    else
        print_status "Creating .env file template..."
        cat > .env << EOF
# Agentic Article Writer - Environment Variables
# =============================================
# Fill in your actual API keys below

# Required API Keys
OPENAI_API_KEY=your_openai_api_key_here
SERPER_API_KEY=your_serper_api_key_here

# Optional: Phoenix Tracing Configuration
# Uncomment and fill in if you want to use Phoenix for observability
# PHOENIX_API_KEY=your_phoenix_api_key_here
# PHOENIX_PROJECT_NAME=your_project_name_here
# PHOENIX_COLLECTOR_ENDPOINT=your_phoenix_collector_endpoint_here

# Optional: Additional Configuration
# LOG_LEVEL=INFO
# MAX_LOG_SIZE=10485760
# LOG_BACKUP_COUNT=5
EOF
        print_success "Created .env file template"
        print_warning "Please edit .env file and add your API keys before running the application"
    fi
}

# Function to setup virtual environment
setup_venv() {
    print_status "Setting up Python virtual environment..."
    
    if [ -d "venv" ]; then
        print_warning "Virtual environment already exists"
    else
        python3 -m venv venv
        print_success "Virtual environment created"
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Upgrade pip
    print_status "Upgrading pip..."
    pip install --upgrade pip > /dev/null 2>&1
    
    # Install dependencies
    print_status "Installing dependencies..."
    pip install -r requirements.txt > /dev/null 2>&1
    
    print_success "Virtual environment setup complete"
}

# Function to create logs directory
setup_logs() {
    print_status "Setting up logging directory..."
    
    if [ ! -d "logs" ]; then
        mkdir -p logs
        print_success "Created logs directory"
    else
        print_warning "Logs directory already exists"
    fi
}

# Function to load .env file
load_env_file() {
    print_status "Loading environment variables from .env file..."
    
    if [ -f .env ]; then
        # Load .env file, handling spaces around equals signs
        export $(grep -v '^#' .env | sed 's/ *= */=/' | xargs)
        print_success "Environment variables loaded from .env file"
        
        # Debug: Show loaded variables (without exposing full keys)
        if [ -n "$OPENAI_API_KEY" ] && [ "$OPENAI_API_KEY" != "your_openai_api_key_here" ]; then
            print_status "OPENAI_API_KEY: ${OPENAI_API_KEY:0:10}..."
        fi
        if [ -n "$SERPER_API_KEY" ] && [ "$SERPER_API_KEY" != "your_serper_api_key_here" ]; then
            print_status "SERPER_API_KEY: ${SERPER_API_KEY:0:10}..."
        fi
        if [ -n "$PHOENIX_API_KEY" ] && [ "$PHOENIX_API_KEY" != "your_phoenix_api_key_here" ]; then
            print_status "PHOENIX_API_KEY: ${PHOENIX_API_KEY:0:10}..."
        fi
    else
        print_warning ".env file not found, using system environment variables"
    fi
}

# Function to check environment variables
check_env_vars() {
    print_status "Checking environment variables..."
    
    local missing_vars=()
    local needs_setup=false
    
    if [ -z "$OPENAI_API_KEY" ] || [ "$OPENAI_API_KEY" = "your_openai_api_key_here" ]; then
        missing_vars+=("OPENAI_API_KEY")
        needs_setup=true
    fi
    
    if [ -z "$SERPER_API_KEY" ] || [ "$SERPER_API_KEY" = "your_serper_api_key_here" ]; then
        missing_vars+=("SERPER_API_KEY")
        needs_setup=true
    fi
    
    if [ ${#missing_vars[@]} -gt 0 ]; then
        print_error "Missing or incomplete API keys:"
        for var in "${missing_vars[@]}"; do
            echo "  - $var"
        done
        echo ""
        print_warning "Please edit the .env file and add your API keys:"
        echo ""
        echo "1. OPENAI_API_KEY:"
        echo "   • Go to https://platform.openai.com/api-keys"
        echo "   • Create a new API key"
        echo "   • Copy the key and paste it in your .env file"
        echo ""
        echo "2. SERPER_API_KEY:"
        echo "   • Go to https://serper.dev/"
        echo "   • Sign up for a free account"
        echo "   • Get your API key from the dashboard"
        echo "   • Copy the key and paste it in your .env file"
        echo ""
        echo "After setting up your API keys, run this script again:"
        echo "  ./start_app.sh"
        echo ""
        return 1
    fi
    
    print_success "All required environment variables are set"
    return 0
}

# Function to check Python dependencies
check_dependencies() {
    print_status "Checking Python dependencies..."
    
    if ! command_exists python3; then
        print_error "Python 3 is not installed or not in PATH"
        print_error "Please install Python 3 first:"
        echo "  • macOS: brew install python3"
        echo "  • Or download from: https://www.python.org/downloads/"
        return 1
    fi
    
    if ! file_exists "requirements.txt"; then
        print_error "requirements.txt not found"
        return 1
    fi
    
    # Check if virtual environment exists, create if not
    if [ ! -d "venv" ]; then
        print_warning "Virtual environment not found. Creating one..."
        setup_venv
    else
        # Activate existing virtual environment
        source venv/bin/activate
        print_status "Activating existing virtual environment..."
        
        # Check if dependencies are installed
        if ! python -c "import crewai" 2>/dev/null; then
            print_warning "Dependencies not found. Installing..."
            pip install -r requirements.txt > /dev/null 2>&1
        fi
    fi
    
    print_success "Dependencies are ready"
    return 0
}

# Function to test Phoenix connection
test_phoenix_connection() {
    print_status "Testing Phoenix tracing connection..."
    
    if [ -n "$PHOENIX_API_KEY" ] && [ -n "$PHOENIX_COLLECTOR_ENDPOINT" ] && [ "$PHOENIX_API_KEY" != "your_phoenix_api_key_here" ]; then
        print_status "Phoenix configuration detected, testing connection..."
        
        # Activate virtual environment
        source venv/bin/activate
        
        if python3 test_phoenix_connection.py > /dev/null 2>&1; then
            print_success "Phoenix tracing connection successful"
        else
            print_warning "Phoenix tracing connection failed, continuing without tracing"
        fi
    else
        print_warning "Phoenix configuration not found, skipping tracing setup"
        print_warning "To enable Phoenix tracing, uncomment and fill in Phoenix variables in .env file"
    fi
}

# Function to show API key instructions
show_api_instructions() {
    print_header "API Key Setup Instructions"
    
    echo "To use the Agentic Article Writer, you need to obtain the following API keys:"
    echo ""
    echo "1. OPENAI_API_KEY:"
    echo "   • Go to https://platform.openai.com/api-keys"
    echo "   • Create a new API key"
    echo "   • Copy the key and paste it in your .env file"
    echo ""
    echo "2. SERPER_API_KEY:"
    echo "   • Go to https://serper.dev/"
    echo "   • Sign up for a free account"
    echo "   • Get your API key from the dashboard"
    echo "   • Copy the key and paste it in your .env file"
    echo ""
    echo "3. PHOENIX_API_KEY (Optional - for tracing):"
    echo "   • Go to https://app.phoenix.arize.com/"
    echo "   • Sign up for a free account"
    echo "   • Get your API key and project details"
    echo "   • Copy the keys and paste them in your .env file"
    echo ""
    echo "After setting up your API keys, run:"
    echo "  ./start_app.sh"
    echo ""
}

# Function to start the application
start_application() {
    print_header "Starting Agentic Article Writer"
    
    # Test Phoenix connection first (before showing user-friendly messages)
    test_phoenix_connection
    
    print_status "Launching CLI application..."
    echo ""
    echo -e "${CYAN}🚀 Agentic Article Writer - CLI Version${NC}"
    echo -e "${CYAN}=====================================${NC}"
    echo ""
    echo -e "${YELLOW}Features:${NC}"
    echo "  • Multi-agent article generation"
    echo "  • Requirements validation and clarification"
    echo "  • Web research capabilities"
    echo "  • Professional article output"
    echo "  • Comprehensive logging"
    if [ -n "$PHOENIX_API_KEY" ] && [ "$PHOENIX_API_KEY" != "your_phoenix_api_key_here" ]; then
        echo "  • Phoenix tracing and monitoring"
    fi
    echo ""
    echo -e "${YELLOW}Commands:${NC}"
    echo "  • Type your article request"
    echo "  • The AI assistant will guide you through the process"
    echo "  • Type 'quit' or 'exit' to exit application"
    echo ""
    echo -e "${GREEN}Ready to generate professional articles!${NC}"
    echo ""
    
    # Start the application using native CrewAI CLI
    crewai chat
}

# Function to show help
show_help() {
    echo "Agentic Article Writer - All-in-One Startup Script"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -h, --help     Show this help message"
    echo "  -s, --setup    Setup environment only (don't start app)"
    echo "  -t, --test     Test Phoenix connection only"
    echo "  -c, --check    Check environment and dependencies only"
    echo ""
    echo "Examples:"
    echo "  $0              # Complete setup and start the application"
    echo "  $0 --setup      # Setup environment only"
    echo "  $0 --test       # Test Phoenix connection"
    echo "  $0 --check      # Check setup without starting"
    echo ""
    echo "First time setup:"
    echo "  1. Run: ./start_app.sh --setup"
    echo "  2. Edit .env file with your API keys"
    echo "  3. Run: ./start_app.sh"
}

# Main function
main() {
    local setup_only=false
    local test_only=false
    local check_only=false
    
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_help
                exit 0
                ;;
            -s|--setup)
                setup_only=true
                shift
                ;;
            -t|--test)
                test_only=true
                shift
                ;;
            -c|--check)
                check_only=true
                shift
                ;;
            *)
                print_error "Unknown option: $1"
                show_help
                exit 1
                ;;
        esac
    done
    
    # Setup only
    if [ "$setup_only" = true ]; then
        print_header "Environment Setup"
        create_env_template
        setup_venv
        setup_logs
        print_success "Environment setup complete!"
        echo ""
        show_api_instructions
        exit 0
    fi
    
    # Test Phoenix connection only
    if [ "$test_only" = true ]; then
        print_header "Phoenix Connection Test"
        load_env_file
        test_phoenix_connection
        exit 0
    fi
    
    # Check setup only
    if [ "$check_only" = true ]; then
        print_header "System Check"
        load_env_file
        check_env_vars
        check_dependencies
        test_phoenix_connection
        print_success "System check completed"
        exit 0
    fi
    
    # Full startup sequence
    print_header "Agentic Article Writer - Complete Setup & Startup"
    
    # Setup environment if needed
    create_env_template
    setup_venv
    setup_logs
    
    # Load environment variables from .env file
    load_env_file
    
    # Check environment variables
    if ! check_env_vars; then
        exit 1
    fi
    
    # Check and setup dependencies
    if ! check_dependencies; then
        exit 1
    fi
    
    # Start the application
    start_application
}

# Make script executable
chmod +x "$0"

# Run main function with all arguments
main "$@"
