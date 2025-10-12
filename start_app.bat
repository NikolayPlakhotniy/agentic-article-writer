@echo off
setlocal enabledelayedexpansion

REM Agentic Article Writer - All-in-One Startup Script for Windows
REM =============================================================
REM This script handles complete setup and startup of the application
REM Run with: start_app.bat

REM Colors for output (Windows 10+ supports ANSI colors)
set "RED=[91m"
set "GREEN=[92m"
set "YELLOW=[93m"
set "BLUE=[94m"
set "PURPLE=[95m"
set "CYAN=[96m"
set "NC=[0m"

REM Function to print colored output
:print_status
echo %BLUE%[INFO]%NC% %~1
goto :eof

:print_success
echo %GREEN%[SUCCESS]%NC% %~1
goto :eof

:print_warning
echo %YELLOW%[WARNING]%NC% %~1
goto :eof

:print_error
echo %RED%[ERROR]%NC% %~1
goto :eof

:print_header
echo %PURPLE%================================%NC%
echo %PURPLE%~1%NC%
echo %PURPLE%================================%NC%
goto :eof

REM Function to check if command exists
:command_exists
where %1 >nul 2>&1
if %errorlevel% == 0 (
    set "command_exists_result=1"
) else (
    set "command_exists_result=0"
)
goto :eof

REM Function to check if file exists
:file_exists
if exist "%~1" (
    set "file_exists_result=1"
) else (
    set "file_exists_result=0"
)
goto :eof

REM Function to create .env file template
:create_env_template
call :print_status "Setting up environment configuration..."

if exist ".env" (
    call :print_warning ".env file already exists, keeping existing configuration"
) else (
    call :print_status "Creating .env file template..."
    (
        echo # Agentic Article Writer - Environment Variables
        echo # =============================================
        echo # Fill in your actual API keys below
        echo.
        echo # Required API Keys
        echo OPENAI_API_KEY=your_openai_api_key_here
        echo SERPER_API_KEY=your_serper_api_key_here
        echo.
        echo # Optional: Phoenix Tracing Configuration
        echo # Uncomment and fill in if you want to use Phoenix for observability
        echo # PHOENIX_API_KEY=your_phoenix_api_key_here
        echo # PHOENIX_PROJECT_NAME=your_project_name_here
        echo # PHOENIX_COLLECTOR_ENDPOINT=your_phoenix_collector_endpoint_here
        echo.
        echo # Optional: Additional Configuration
        echo # LOG_LEVEL=INFO
        echo # MAX_LOG_SIZE=10485760
        echo # LOG_BACKUP_COUNT=5
    ) > .env
    call :print_success "Created .env file template"
    call :print_warning "Please edit .env file and add your API keys before running the application"
)
goto :eof

REM Function to setup virtual environment
:setup_venv
call :print_status "Setting up Python virtual environment..."

if exist "venv" (
    call :print_warning "Virtual environment already exists"
) else (
    python -m venv venv
    call :print_success "Virtual environment created"
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Upgrade pip
call :print_status "Upgrading pip..."
python -m pip install --upgrade pip >nul 2>&1

REM Install dependencies
call :print_status "Installing dependencies..."
pip install -r requirements.txt >nul 2>&1

call :print_success "Virtual environment setup complete"
goto :eof

REM Function to create logs directory
:setup_logs
call :print_status "Setting up logging directory..."

if not exist "logs" (
    mkdir logs
    call :print_success "Created logs directory"
) else (
    call :print_warning "Logs directory already exists"
)
goto :eof

REM Function to load .env file
:load_env_file
call :print_status "Loading environment variables from .env file..."

if exist ".env" (
    REM Load .env file
    for /f "usebackq tokens=1,2 delims==" %%a in (".env") do (
        if not "%%a"=="" if not "%%a:~0,1%"=="#" (
            set "%%a=%%b"
        )
    )
    call :print_success "Environment variables loaded from .env file"
    
    REM Debug: Show loaded variables (without exposing full keys)
    if defined OPENAI_API_KEY (
        if not "!OPENAI_API_KEY!"=="your_openai_api_key_here" (
            call :print_status "OPENAI_API_KEY: !OPENAI_API_KEY:~0,10!..."
        )
    )
    if defined SERPER_API_KEY (
        if not "!SERPER_API_KEY!"=="your_serper_api_key_here" (
            call :print_status "SERPER_API_KEY: !SERPER_API_KEY:~0,10!..."
        )
    )
    if defined PHOENIX_API_KEY (
        if not "!PHOENIX_API_KEY!"=="your_phoenix_api_key_here" (
            call :print_status "PHOENIX_API_KEY: !PHOENIX_API_KEY:~0,10!..."
        )
    )
) else (
    call :print_warning ".env file not found, using system environment variables"
)
goto :eof

REM Function to check environment variables
:check_env_vars
call :print_status "Checking environment variables..."

set "missing_vars="
set "needs_setup=false"

if not defined OPENAI_API_KEY (
    set "missing_vars=!missing_vars! OPENAI_API_KEY"
    set "needs_setup=true"
) else if "!OPENAI_API_KEY!"=="your_openai_api_key_here" (
    set "missing_vars=!missing_vars! OPENAI_API_KEY"
    set "needs_setup=true"
)

if not defined SERPER_API_KEY (
    set "missing_vars=!missing_vars! SERPER_API_KEY"
    set "needs_setup=true"
) else if "!SERPER_API_KEY!"=="your_serper_api_key_here" (
    set "missing_vars=!missing_vars! SERPER_API_KEY"
    set "needs_setup=true"
)

if not "!missing_vars!"=="" (
    call :print_error "Missing or incomplete API keys:!missing_vars!"
    echo.
    call :print_warning "Please edit the .env file and add your API keys:"
    echo.
    echo 1. OPENAI_API_KEY:
    echo    • Go to https://platform.openai.com/api-keys
    echo    • Create a new API key
    echo    • Copy the key and paste it in your .env file
    echo.
    echo 2. SERPER_API_KEY:
    echo    • Go to https://serper.dev/
    echo    • Sign up for a free account
    echo    • Get your API key from the dashboard
    echo    • Copy the key and paste it in your .env file
    echo.
    echo After setting up your API keys, run this script again:
    echo   start_app.bat
    echo.
    exit /b 1
)

call :print_success "All required environment variables are set"
goto :eof

REM Function to check Python dependencies
:check_dependencies
call :print_status "Checking Python dependencies..."

call :command_exists python
if "!command_exists_result!"=="0" (
    call :print_error "Python is not installed or not in PATH"
    call :print_error "Please install Python first:"
    echo   • Download from: https://www.python.org/downloads/
    echo   • Make sure to check "Add Python to PATH" during installation
    exit /b 1
)

if not exist "requirements.txt" (
    call :print_error "requirements.txt not found"
    exit /b 1
)

REM Check if virtual environment exists, create if not
if not exist "venv" (
    call :print_warning "Virtual environment not found. Creating one..."
    call :setup_venv
) else (
    REM Activate existing virtual environment
    call venv\Scripts\activate.bat
    call :print_status "Activating existing virtual environment..."
    
    REM Check if dependencies are installed
    python -c "import crewai" >nul 2>&1
    if errorlevel 1 (
        call :print_warning "Dependencies not found. Installing..."
        pip install -r requirements.txt >nul 2>&1
    )
)

call :print_success "Dependencies are ready"
goto :eof

REM Function to test Phoenix connection
:test_phoenix_connection
call :print_status "Testing Phoenix tracing connection..."

if defined PHOENIX_API_KEY (
    if defined PHOENIX_COLLECTOR_ENDPOINT (
        if not "!PHOENIX_API_KEY!"=="your_phoenix_api_key_here" (
            call :print_status "Phoenix configuration detected, testing connection..."
            
            REM Activate virtual environment
            call venv\Scripts\activate.bat
            
            python test_phoenix_connection.py >nul 2>&1
            if errorlevel 1 (
                call :print_warning "Phoenix tracing connection failed, continuing without tracing"
            ) else (
                call :print_success "Phoenix tracing connection successful"
            )
        ) else (
            call :print_warning "Phoenix configuration not found, skipping tracing setup"
        )
    ) else (
        call :print_warning "Phoenix configuration not found, skipping tracing setup"
    )
) else (
    call :print_warning "Phoenix configuration not found, skipping tracing setup"
    call :print_warning "To enable Phoenix tracing, uncomment and fill in Phoenix variables in .env file"
)
goto :eof

REM Function to show API key instructions
:show_api_instructions
call :print_header "API Key Setup Instructions"

echo To use the Agentic Article Writer, you need to obtain the following API keys:
echo.
echo 1. OPENAI_API_KEY:
echo    • Go to https://platform.openai.com/api-keys
echo    • Create a new API key
echo    • Copy the key and paste it in your .env file
echo.
echo 2. SERPER_API_KEY:
echo    • Go to https://serper.dev/
echo    • Sign up for a free account
echo    • Get your API key from the dashboard
echo    • Copy the key and paste it in your .env file
echo.
echo 3. PHOENIX_API_KEY (Optional - for tracing):
echo    • Go to https://app.phoenix.arize.com/
echo    • Sign up for a free account
echo    • Get your API key and project details
echo    • Copy the keys and paste them in your .env file
echo.
echo After setting up your API keys, run:
echo   start_app.bat
echo.
goto :eof

REM Function to start the application
:start_application
call :print_header "Starting Agentic Article Writer"

REM Test Phoenix connection first
call :test_phoenix_connection

call :print_status "Launching CLI application..."
echo.
echo %CYAN%🚀 Agentic Article Writer - CLI Version%NC%
echo %CYAN%=====================================%NC%
echo.
echo %YELLOW%Features:%NC%
echo   • Multi-agent article generation
echo   • Requirements validation and clarification
echo   • Web research capabilities
echo   • Professional article output
echo   • Comprehensive logging
if defined PHOENIX_API_KEY (
    if not "!PHOENIX_API_KEY!"=="your_phoenix_api_key_here" (
        echo   • Phoenix tracing and monitoring
    )
)
echo.
echo %YELLOW%Commands:%NC%
echo   • Type your article request
echo   • The AI assistant will guide you through the process
echo   • Type 'quit' or 'exit' to exit application
echo.
echo %GREEN%Ready to generate professional articles!%NC%
echo.

REM Start the application using native CrewAI CLI
crewai run
goto :eof

REM Function to show help
:show_help
echo Agentic Article Writer - All-in-One Startup Script for Windows
echo.
echo Usage: %~nx0 [OPTIONS]
echo.
echo Options:
echo   -h, --help     Show this help message
echo   -s, --setup    Setup environment only (don't start app)
echo   -t, --test     Test Phoenix connection only
echo   -c, --check    Check environment and dependencies only
echo.
echo Examples:
echo   %~nx0              # Complete setup and start the application
echo   %~nx0 --setup      # Setup environment only
echo   %~nx0 --test       # Test Phoenix connection
echo   %~nx0 --check      # Check setup without starting
echo.
echo First time setup:
echo   1. Run: %~nx0 --setup
echo   2. Edit .env file with your API keys
echo   3. Run: %~nx0
goto :eof

REM Main function
:main
set "setup_only=false"
set "test_only=false"
set "check_only=false"

REM Parse command line arguments
:parse_args
if "%~1"=="" goto :args_done
if "%~1"=="-h" goto :show_help
if "%~1"=="--help" goto :show_help
if "%~1"=="-s" (
    set "setup_only=true"
    shift
    goto :parse_args
)
if "%~1"=="--setup" (
    set "setup_only=true"
    shift
    goto :parse_args
)
if "%~1"=="-t" (
    set "test_only=true"
    shift
    goto :parse_args
)
if "%~1"=="--test" (
    set "test_only=true"
    shift
    goto :parse_args
)
if "%~1"=="-c" (
    set "check_only=true"
    shift
    goto :parse_args
)
if "%~1"=="--check" (
    set "check_only=true"
    shift
    goto :parse_args
)
call :print_error "Unknown option: %~1"
call :show_help
exit /b 1

:args_done

REM Setup only
if "!setup_only!"=="true" (
    call :print_header "Environment Setup"
    call :create_env_template
    call :setup_venv
    call :setup_logs
    call :print_success "Environment setup complete!"
    echo.
    call :show_api_instructions
    exit /b 0
)

REM Test Phoenix connection only
if "!test_only!"=="true" (
    call :print_header "Phoenix Connection Test"
    call :load_env_file
    call :test_phoenix_connection
    exit /b 0
)

REM Check setup only
if "!check_only!"=="true" (
    call :print_header "System Check"
    call :load_env_file
    call :check_env_vars
    call :check_dependencies
    call :test_phoenix_connection
    call :print_success "System check completed"
    exit /b 0
)

REM Full startup sequence
call :print_header "Agentic Article Writer - Complete Setup ^& Startup"

REM Setup environment if needed
call :create_env_template
call :setup_venv
call :setup_logs

REM Load environment variables from .env file
call :load_env_file

REM Check environment variables
call :check_env_vars
if errorlevel 1 exit /b 1

REM Check and setup dependencies
call :check_dependencies
if errorlevel 1 exit /b 1

REM Start the application
call :start_application

REM End of script
goto :eof
