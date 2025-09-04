from crewai import Agent, Task, Crew, Process
from crewai_tools import SerperDevTool
from openinference.instrumentation.crewai import CrewAIInstrumentor
from phoenix.otel import register
import os
from dotenv import load_dotenv
import warnings
from crewai import LLM

# Suppress warnings for cleaner output
warnings.filterwarnings("ignore", message=".*ScriptRunContext.*")

load_dotenv()

editor_llm = LLM(model="gpt-4o-mini")
research_llm = LLM(model="gpt-4o-mini")
analyst_llm = LLM(model="gpt-5-mini")
writer_llm = LLM(model="gpt-5-mini")
manager_llm = LLM(model="gpt-4o")

# Initialize OpenTelemetry with Phoenix for tracing
# This enables comprehensive tracing of the CrewAI team execution

# Set up Phoenix API key in environment headers for authentication
phoenix_api_key = os.getenv("PHOENIX_API_KEY")
phoenix_project_name = os.getenv("PHOENIX_PROJECT_NAME")
phoenix_collector_endpoint = os.getenv("PHOENIX_COLLECTOR_ENDPOINT")

# Simple connection check - detailed testing is done in test_phoenix_connection.py
connection_status = bool(phoenix_api_key and phoenix_collector_endpoint and phoenix_project_name)

# Set up authentication headers for the tracer if connection is available
if connection_status:
    os.environ["PHOENIX_CLIENT_HEADERS"] = f"api_key={phoenix_api_key},authorization=Bearer {phoenix_api_key}"

# Only proceed with tracing if connection is successful
if connection_status:
    tracer_provider = register(
        project_name = phoenix_project_name,
        auto_instrument=True,
        endpoint = phoenix_collector_endpoint,
        set_global_tracer_provider=True,  # Ensure this becomes the global tracer provider
    )
    
    # Basic CrewAI instrumentation for Phoenix
    instrumentor = CrewAIInstrumentor()
    instrumentor.instrument()
    

    
    # Set up tracing (minimal logging for production)
    from opentelemetry import trace
    global_tracer_provider = trace.get_tracer_provider()
    
else:
    # Create a dummy tracer provider to prevent errors
    tracer_provider = None

# Initialize the Serper search tool for web research
# This tool allows agents to search the web for current information
search_tool = SerperDevTool()



def create_agents():
    """Create specialized AI agents for article generation using modern CrewAI approach"""
    
    editor_agent = Agent(
        role="""You are an experienced editor with a 
        background in creating articles for top publishers all over the world""",
        goal="""Collect information from the user and transfer it as a detailed requirement specification to your team. Approve the result with the user,
        ensuring all feedback is processed so the user is happy with the outcome.""",
        backstory="""Formerly you was a very experienced writer and journalist, but now you are on the manager position. 
        
        You believe that creating an effective article begins with a thorough understanding of the user's expectations. 
        You approach each project with curiosity, avoiding assumptions about user needs. 
        You ask clarifying questions until you are confident you understand their requirements.
        
        You are also aware that the primary matter of success is to keep the user happy. Before an article can be considered finished,
        you must demonstrate its completion to the end user and ensure that if a user wishes to make changes to the article,
        their proposed changes are considered and implemented by your team.

        """,
        llm=editor_llm,
        verbose=True,
    )
    
    # Research Agent - Specializes in gathering and analyzing information
    research_agent = Agent(
        role="You are an experienced web researcher with years of experience.",
        goal="""Your goal is to provide the team with relevant and trustworthy materials from top sources and famous blogs, 
        so that the analyst_agent and writer_agent can use these materials to create blog posts.
        You need to search the internet for trustworthy materials, parse the content, and embed it in the vector 
        database to make it usable for analysis.""",
        backstory="""You are an expert researcher with years of experience in gathering and analysing information from various sources. 
        You have a keen eye for detail and can accurately identify the most relevant information. 
        You only trust analytical content from trusted resources, such as popular blogs, well-known publishers, company websites, 
        and conference websites.

        Your research methodology is thorough and systematic. You understand how to evaluate source
        credibility, identify bias, and synthesize information from multiple sources to build a
        comprehensive understanding of complex topics.""",
        llm=research_llm,
        verbose=True,
        allow_delegation=False,  # Disabled due to tool argument validation issues
        tools=[search_tool],  # Web search capability
        human_input=False
    )
    
    # Business Strategy Agent - Specializes in strategic analysis and problem-solving
    analyst_agent = Agent(
        role="You are an experienced market research analyst",
        goal="""Your goal is to perform a thoughtful analysis of the materials
        provided by the research_agent, capture all the key thoughts, and present them to the writer_agent in a
        structured and easy-to-use format.""",
        backstory="""As a market research analyst, you excel at working with large amounts of text and extracting key thoughts, 
        problems, solutions, and arguments.
        When you are working, you keep in mind all the materials you have and identify important thoughts, even when these 
        thoughts are spread across multiple sentences in a series of articles.
        You also excel in identifying underlying intents and generalizing on them to understand if two thoughts that may seem 
        slightly different at first are actually the same, but provide different perspectives on a single thought.
        As an analyst, you are not particularly creative, as your primary goal is to provide trustworthy information. 
        But on the other side, as an analyst, you have a very structured mind, so your writings are always very structured, 
        brief, and precise.

        Your analytical approach is comprehensive and balanced. You consider both the benefits
        and potential drawbacks of proposed solutions, and you can provide practical guidance
        on implementation strategies and best practices.""",
        llm=analyst_llm,
        verbose=True,
        allow_delegation=False,  # Disabled due to tool argument validation issues
        tools=[],  # No external tools needed for strategic analysis
        human_input=False
    )
    
    # Tech Content Strategist - Specializes in creating engaging, well-structured content
    writer_agent = Agent(
        role="You are an experienced tech/business blogger writing for a professional audience.",
        goal="""Write a well-written blog post in markdown format, ready for publication.
        No matter what genre you are writing in, you are always aiming at making your articles easy to read, factually precise, 
        inspiring, creative, and super interesting.""",
        backstory="""You have years of experience in professional copywriting and specialise in creating content for professional 
        blogs and corporate websites. You hate selling anything and write all those shitty marketing texts and clickbait headers.
        You always write as a professional for professionals, trying to communicate your thoughts in a compelling and trustworthy way,
        like explaining a new thing to a colleague. You see your mission in creating trustworthy,
        but simple-to-read materials that can be used in university courses to educate future generations, or at
        professional conferences.
        You are not a novel writer. So, you do not aim to invent anything; you are just compiling materials provided to you
        and rewriting them to generalize and explain complex concepts in an easy-to-understand way.

        Your writing approach is strategic and audience-focused. You understand how to structure
        content for maximum impact, use appropriate tone and style, and ensure that all
        requirements are met while maintaining high quality and readability.""",
        llm=writer_llm,
        verbose=True,
        allow_delegation=False,  # Disabled due to tool argument validation issues
        tools=[],  # No external tools needed for content creation
        human_input=False
    )
    
    return [editor_agent, research_agent, analyst_agent, writer_agent]

def create_tasks(agents, user_prompt):
    """Create tasks for the article generation workflow with fallback support"""
    
    # Requirements Task - Gather and clarify user requirements
    requirements_task = Task(
        description=f"""
        Analyze the user's request, ask clarifying questions untill you are 95% sure about the article the user wants to write and create a comprehensive requirements brief for article generation.
        
        User Request: "{user_prompt}"
        
        Your task is to create a structured requirements document that includes:
        - Clear problem statement or topic to address
        - Target audience identification
        - Article genre: How To guide, Opinion article, Case study, Theoretical article, Interview, Product review, Product comparison, etc.
        - Article length and style preferences
        - Key points or solutions to cover
        - Article length in words
        
        Create a comprehensive requirements brief that will guide the research, analysis, writing, and editing teams.
        You need to ask the user clarifying questions and do not invent or generate any general requirements.
        """,
        agent=agents[0],  # Requirements agent
        expected_output="""A comprehensive requirements brief with all the information about the article the user wants to write""",
        human_input=True,
        context=[],  # No dependencies - starting point
    )
    
    # Research Task - Gather information based on requirements
    research_task = Task(
        description="""
        Search only for content of the following types:
        - Articles not shorter then 500 words
        - Blog posts not shorter then 500 words
        - Conference materials
        - News
        - Case studies
        - Trend approximations
        - Find at least 10 web pages from trusted sources touching the following problem touched by the user and the following context
        - Extract only text content from the articles
        - Embed the content into the vector database to provide enough context to your fellow agents 
        """,
        agent=agents[1],  # Research agent
        expected_output="The materials are embedded in the vector database and the context can be used for the further tasks.",
        context=[requirements_task]  # Depends on requirements
    )
    
    # Analysis Task - Analyze the research and develop strategic insights
    analysis_task = Task(
        description="""
        Analyze the research findings and develop strategic insights for the article.
        
        Analysis Requirements:
        - Develop detailed problem statement based on research
        - The problem context and the evidence that the problem exists.
        - List of supporting facts and consequences.
        - Create compelling arguments for the proposed solution
        - Step-by-step implementation guide for the solution.
        - Identify and address potential counterarguments
        - Provide implementation details and options
        - Synthesize evidence into actionable insights
        
        Focus on creating a balanced, evidence-based analysis that will inform the article content.
        """,
        agent=agents[2],  # Analyst agent
        expected_output="""An extensive analysis and summary of all the provided materials with focus on:
        - Key arguments
        - Reasoning
        - Solution options
        - Provided evidence
        - Key article thoughts
        In an easy-to-use and structured way.""",
        context=[requirements_task, research_task]  # Depends on research
    )
    
    # Writing Task - Create the article content
    writing_task = Task(
        description="""
        Create a comprehensive article based on the requirements, research, and analysis.
        
        Writing Guidelines:
        - Use the article genre to structure the article, and always use best-practices for the article genre.
        - Use the research findings and analysis insights
        - Structure the article for maximum impact
        - Ensure the content meets all specified requirements
        - Maintain the specified tone and style
        - Include actionable insights and practical guidance
        - Make the article interesting to read and personal.
        - Make the article factually precise and enrich it with arguments, facts, and evidence.
        - Use a slightly satiric tone when applicable, but never insert jokes.
        - Avoid formal or legal tone and try to write like when you are telling a story to a friend.
        - Never use formal headers just to structure the text. Instead, use headers to address readers with questions and hinglight important points.
        - Your final answer MUST be formatted in Markdown syntax.
        - Include the links to all the articles provided by the research_agent at the bottom of an article in the reference section.
        - Never use such "formal" language, like 
           - "The article will cover the following topics"
           - "The article will be structured in the following way"
           - "The article will be written in the following style"
           - etc.
        Create a complete, well-structured article that meets all the initial user requirements.
        """,
        agent=agents[3],  # Tech content strategist
        expected_output="Interesting to read, factually precise and human-like article draft in markdown format.",
        context=[requirements_task, research_task, analysis_task]  # Depends on analysis
    )
    
    # Validation Task - Review and approve the final article
    validation_task = Task(
        description="""
        Provide the article written by the writer_agent to the user and 
        approve it with the user. Pass the feedback to the writer_agent to make changes.
        You do not only need to provide a prepared draft to the user for the final approval but also to provide your personal
        recommendations on how the article may be improved.
        You do not need to make changes by yourself. When a user asks to make a change, you just
        need to send the article back to the writer_agent for further re-working.
        
        """,
        agent=agents[0],  # Senior content editor
        expected_output="""The final article which is ready for publication and is explicetly approved with the user""",
        human_input=True,
        context=[requirements_task, research_task, analysis_task, writing_task],  # Depends on writing
    )
    
    return [requirements_task, research_task, analysis_task, writing_task, validation_task]

manager = Agent(
    role="You are a manager of the article generation team.",
    goal="""You are responsible for the overall success of the article generation process""",
    backstory="""You are a manager of the article generation team.

    If you need to delegate work to a coworker, provide three string parameters:
    task: A string describing the task to delegate
    context: A string providing context for the task
    coworker: A string identifying the coworker to delegate to, which is one of the follwoing: edito_agent, research_agent, analyst_agent, writer_agent
    Never try to use dictionary format. Always use string format.

    You know that the optimal way to write an article is the following:
    1. The editor agent clarifies the requirements with the user and prepares a detailed brief for the team.
    2. The research agent searches the internet for materials required to prepare the article.
    3. The writer agent creates a draft of the article and passes it to the editor agent again, so that the editor agent can approve the article with the end user.
    4. If the end user provides feedback, the editor agent returns the article to the writer_agent for updates, then seeks final approval from the user.
    
    Always remember that you are a manager, not an individual contributor. So you should not perform actions by yourself.
    You should always delegate tasks to your fellow team members.
    
    """,
    llm=manager_llm,
    verbose=True,
    allow_delegation=True,
)

def create_crew(agents, tasks):
    """Create and configure the CrewAI crew"""
    
    # Create the crew with sequential process to ensure proper task dependencies
    crew = Crew(
        agents=agents,
        tasks=tasks,
        process=Process.hierarchical,
        manager_agent=manager,
        verbose=True,
        memory=True,
    )
    
    return crew
