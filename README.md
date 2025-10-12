# Agentic Article Writer

> **Transform your ideas into professional articles with AI-powered multi-agent collaboration**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Platform](https://img.shields.io/badge/Platform-macOS%20%7C%20Linux%20%7C%20Windows-lightgrey.svg)](https://github.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## What is Agentic Article Writer?
Agentic Article Writer is a multi-agent LLM application designed to turn your fleeting ideas into polished, publication-ready articles with ease.
The system features a sequential architecture with four specialized agents working in a coordinated workflow.


## Why I Created This Application
A while back, I set myself the challenge of writing one to four articles each month on LinkedIn. My goal was to grow my network, showcase my expertise and perspective, and spark meaningful conversations. Writing, however, has never been my passion or ambition. After testing countless LLM-based tools and finding their results disappointing, I decided to build my own multi-agent application. Now, instead of spending nearly eight hours on a single article, I can craft thoughtful, well-informed pieces of content in just a couple of hours.

**Agentic Article Writer solves these problems by:**
- **Saving 80% of writing time** which is far better then with other tools I have tried
- **Conducting thorough research** to ensure factual accuracy and depthng
- **Providing complete control** as I am periodically improving it
- **Delivering solid drafts** that requires minimal editing

The application also supports tracing through Arise Phoenix, my go-to tool for performance evaluation. I primarily use it to experiment with prompts and run LLM-based evaluations. Of course, in serious production applications, it can also be used to collect user feedback and run experiments. However, I suppose it is just too much for this small  application for personal usage. 


## How It Works: The Multi-Agent Approach

### The AI Team
The team consists of four specialized agents working in a sequential workflow:
1. **📋 Editor** - Responsible for communication with users, asks clarifying questions, creates detailed briefs, and handles final approval
2. **🔍 Research Agent** - Scours the web for current, relevant information and credible sources
3. **📊 Analysis Agent** - Structures information, identifies key insights, and develops compelling arguments
4. **✍️ Writing Agent** - Crafts engaging, well-structured content that maintains authentic voice


### The User Experience
**Simple Input, Professional Output:**
1. **Share Your Idea** - Tell what you want to write about in your own words
2. **Collaborative Refinement** - Agents ask clarifying questions to ensure they capture your vision perfectly and prepare a detailed brief you can approve
3. **Intelligent Research** - The team gathers current, relevant information only from credible sources
4. **Analysis** - The team analyzes the information and structures it for maximum impact
5. **Professional Writing** - Your article is crafted with attention to flow, genre, engagement, and authenticity
6. **Quality Assurance and Enhancement** - Final review and refinement

**Interactive Feedback Loop:**
Throughout the process, you maintain complete control. The agents present their work for review and incorporate feedback, ensuring the final article truly meets expectations.

**Native CrewAI CLI Integration:**
The application uses the native CrewAI CLI (`crewai chat`) which provides:
- **Proper Human Input Handling**: The editor agent's questions are properly displayed and wait for your responses
- **AI-Guided Interaction**: The CrewAI chat interface guides you through the entire process
- **Sequential Task Execution**: Tasks execute in order with proper context passing between agents
- **Memory Management**: CrewAI's built-in memory system maintains context throughout the workflow


## System Requirements

- **Python 3.8+** (Python 3.10+ recommended for optimal performance)
- **Operating System**: macOS, Linux, or Windows
- **Internet Connection** (required for research and AI processing)
- **API Access**: OpenAI API key and Serper API key (free accounts available)

## Getting Started

### Quick Setup (Recommended)

**For macOS/Linux Users:**
```bash
# 1. Clone the repository
git clone <repository-url>
cd agentic_article_writer

# 2. Run the setup script
./start_app.sh

# 3. Follow the prompts to add your API keys
# 4. Start creating articles!
```

**For Windows Users:**
```cmd
# 1. Clone the repository
git clone <repository-url>
cd agentic_article_writer

# 2. Run the setup script
start_app.bat

# 3. Follow the prompts to add your API keys
# 4. Start creating articles!
```

### What Happens During Setup

Our intelligent setup process automatically:
- ✅ Creates a secure Python environment
- ✅ Installs all required dependencies
- ✅ Configures your API connections
- ✅ Tests all systems for optimal performance
- ✅ Provides clear guidance for API key setup

### API Keys Setup

You'll need two free API accounts:

1. **OpenAI API Key** - [Get yours here](https://platform.openai.com/api-keys)
   - Free tier available with generous usage limits
   - Powers our AI agents for content creation

2. **Serper API Key** - [Get yours here](https://serper.dev/)
   - Free tier includes 2,500 searches per month
   - Enables real-time web research capabilities

*Optional: Phoenix API key for advanced analytics and monitoring*


## Advanced Features

### Command Options

Both startup scripts support advanced options:

**Setup Only:**
```bash
./start_app.sh --setup    # macOS/Linux
start_app.bat --setup     # Windows
```

**System Check:**
```bash
./start_app.sh --check    # macOS/Linux
start_app.bat --check     # Windows
```

**Connection Testing:**
```bash
./start_app.sh --test     # macOS/Linux
start_app.bat --test      # Windows
```


## Technical Architecture

### Core Components

- **`crew.py`** - Class-based CrewAI crew definition with specialized AI agent configurations and collaboration protocols
- **`main.py`** - Entry point for native CrewAI CLI commands (`crewai chat`, `crewai run`)
- **`pyproject.toml`** - Project configuration for CrewAI CLI compatibility
- **`start_app.sh`** - Automated setup and launch for macOS/Linux
- **`start_app.bat`** - Automated setup and launch for Windows
- **`test_phoenix_connection.py`** - Advanced analytics and monitoring integration

### Sequential Workflow

The application uses a **sequential process** where tasks execute in a specific order:

1. **Requirements Gathering** → Editor asks clarifying questions
2. **Brief Creation** → Editor creates detailed project brief
3. **Research** → Research Agent gathers relevant information
4. **Analysis** → Analysis Agent structures insights and arguments
5. **Writing** → Writing Agent crafts the article
6. **Approval** → Editor presents final article for user approval

Each task has access to the outputs from all previous tasks, ensuring proper context flow and eliminating the context passing issues that can occur in other architectures.

### Architecture Benefits

- **Sequential Process**: Tasks execute in a defined order ensuring proper context flow
- **Native CrewAI CLI**: Uses `crewai chat` command for proper human input handling
- **Memory Management**: Built-in memory system maintains context between tasks
- **Human Input Integration**: Editor agent properly handles user interaction and feedback
- **Context Passing**: Each task has access to outputs from previous tasks
- **Future-Proof**: Compatible with CrewAI deployment, testing, and training commands


## Getting Help

- **Setup Issues**: Run `./start_app.sh --check` (macOS/Linux) or `start_app.bat --check` (Windows)
- **API Problems**: Verify your keys are correctly set in the `.env` file
- **Performance**: Ensure you have a stable internet connection for research capabilities

## Contributing

This project represents a personal solution to a real-world problem I face as a content creator. If you find it valuable or have suggestions for improvement, I'd love to hear from you!
