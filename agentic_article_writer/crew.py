from crewai import Agent, Task, Crew, Process
from crewai_tools import SerperDevTool
from crewai.tools import BaseTool
from openinference.instrumentation.crewai import CrewAIInstrumentor
from phoenix.otel import register
import os
from dotenv import load_dotenv
import warnings
from crewai import LLM

# Suppress warnings for cleaner output
warnings.filterwarnings("ignore", message=".*ScriptRunContext.*")

# Suppress all the warnings we're seeing
import logging

# Suppress Pydantic warnings
warnings.filterwarnings("ignore", category=DeprecationWarning, module="pydantic.*")
warnings.filterwarnings("ignore", message=".*class-based `config` is deprecated.*")
warnings.filterwarnings("ignore", message=".*`json_encoders` is deprecated.*")

# Suppress Phoenix/OpenTelemetry warnings
warnings.filterwarnings("ignore", message=".*Could not infer collector endpoint protocol.*")
warnings.filterwarnings("ignore", message=".*Overriding of current TracerProvider is not allowed.*")
warnings.filterwarnings("ignore", message=".*Attempting to instrument while already instrumented.*")

# Suppress OpenTelemetry warnings
logging.getLogger("phoenix.otel.otel").setLevel(logging.ERROR)
logging.getLogger("opentelemetry").setLevel(logging.ERROR)

load_dotenv()

# Initialize LLM configurations
editor_llm = LLM(model="gpt-5-mini")
research_llm = LLM(model="gpt-4o-mini")
analyst_llm = LLM(model="gpt-4o-mini")
writer_llm = LLM(model="gpt-5")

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


class AgenticArticleWriter:
    """Multi-agent article generation system using CrewAI"""
    
    def __init__(self):
        # user_prompt will be provided at runtime via kickoff(inputs={...})
        pass
    def editor_agent(self):
        return Agent(
            role="""Experienced article editor and journalist""",
            goal="""Ensure that all the requirements are clear, customer feedback is respected and the user is satisfied with the outcome""",
            backstory="""Formerly you was a very experienced writer and journalist. 
            
            You believe that creating an effective article begins with a thorough understanding of the user's expectations. 
            You approach each project with curiosity, avoiding assumptions about user needs. 
            You ask clarifying questions until you are confident you understand their requirements.

            IMPORTANT: Never write an article by yourself.
            """,
            llm=editor_llm,
            verbose=True,
            tools=[],  # No tools needed - just requirement gathering
        )

    def research_agent(self):
        return Agent(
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
            allow_delegation=False,
            tools=[search_tool],  # Web search capability
        )

    def analyst_agent(self):
        return Agent(
            role="You are an experienced market research analyst",
            goal="""Your goal is to perform a thoughtful analysis of the materials
           , capture all the key thoughts, and present them to your team in a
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
            allow_delegation=False,
            tools=[],  # No external tools needed for strategic analysis
        )

    def writer_agent(self):
        return Agent(
            role="You are an experienced tech/business blogger writing for a professional audience.",
            goal="""Write a well-written blog post in markdown format, ready for publication.
            Focus on creating high-quality content that meets all specified requirements.""",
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
            requirements are met while maintaining high quality and readability.

            When the article draft is ready, you need to iterate approving it with the user untill the user is satisfied with the outcome.
            """,            

            llm=writer_llm,
            verbose=True,
            allow_delegation=False,
            tools=[],  # No tools needed - just writing
        )
    def requirements_task(self):
        return Task(
            description="""
            Analyze the user's request, ask clarifying questions until you are 95% sure about the article the user wants to write.
            User Request: "{user_prompt}"

            You need to clarify at least the following:
            - Target audience
            - Article length in words
            - The core problem user wants to address
            - The main solution user wants to propose
            - Article genre: How To guide, Opinion article, Case study, Theoretical article, Interview, Product review, Product comparison, etc.

            """,
            agent=self.editor_agent(),
            expected_output="""All the additional user requirements and clarifications are added to the context of the article generation process""",
            human_input=True,
            context=[],
        )

    def create_brief(self):
        return Task(
            description="""
            Your task is to create a structured requirements document that includes:
            - Clear problem statement or topic to address
            - Target audience identification
            - Article genre: How To guide, Opinion article, Case study, Theoretical article, Interview, Product review, Product comparison, etc.
            - Article length and style preferences
            - Key points or solutions to cover
            - Article length in words

            Do not invent general requirements, only use the information from the user_prompt.
            """,
            agent=self.editor_agent(),
            expected_output="A comprehensive requirements brief with all the information about the article the user wants to write",
            context=[self.requirements_task()],
            human_input=False,
        )

    def research_task(self):
        return Task(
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
            - Add the materials to the context of the article generation process

            Find 10 articles from trusted sources touching the following problem touched by the user and the following context
            and add them to the context of the article generation process.
            """,
            agent=self.research_agent(),
            expected_output="The materials are added to the context of the article generation process.",
            context=[self.requirements_task(), self.create_brief()],
        )

    def analysis_task(self):
        return Task(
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
            - List all the key thoughts, problems, solutions, and arguments in a structured way.
            
            Focus on creating a balanced, evidence-based analysis that will inform the article content.
            """,
            agent=self.analyst_agent(),
            expected_output="""An extensive analysis and summary of all the provided materials with focus on:
            - Key arguments
            - Reasoning
            - Solution options
            - Provided evidence
            - Key article thoughts
            In an easy-to-use and structured way.""",
            context=[self.requirements_task(), self.create_brief(), self.research_task()],
        )

    def writing_task(self):
        return Task(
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
            - Never use formal headers just to structure the text. Instead, use headers to address readers with questions and highlight important points.
            - Your final answer MUST be formatted in Markdown syntax.
            - Include the links to all the articles provided by the research_agent at the bottom of an article in the reference section.
            - Never use such "formal" language, like 
               - "The article will cover the following topics"
               - "The article will be structured in the following way"
               - "The article will be written in the following style"
               - etc.
            
            Create a complete, well-structured article that meets all the initial user requirements.
            """,
            agent=self.writer_agent(),
            expected_output="Interesting to read, factually precise and human-like article draft in the markdown format.",
            context=[self.requirements_task(), self.create_brief(), self.research_task(), self.analysis_task()],
        )

    def approve_article_task(self):
        return Task(
            description="""
            Review the article that was just completed by the writer agent. The article is available in your context from the previous writing task.
            
            Your task is to:
            1. Retrieve the completed article
            2. Display the complete article to the user in a clear, readable format
            3. Ask the user to review the article and provide feedback
            4. Wait for the user feedback and never proceed without it
            5. If the user approves the article (no feedback), confirm it's ready for publication and the task is complete
            6. If the user provides feedback for changes, then  implement the changes and ask the user to review the changes
            7. Repeat the process until the user is satisfied with the article
            
            Make sure to present the full article content to the user so they can make an informed decision.
            """,
            agent=self.writer_agent(),
            expected_output="The article is approved by user, all their feedback is considered and implemented",
            human_input=True,  # This enables CrewAI's native human input handling
            context=[self.requirements_task(), self.create_brief(), self.research_task(), self.analysis_task(), self.writing_task()],
        )

    def crew(self):
        """Create and configure the CrewAI crew"""
        
        # Create the crew with sequential process to ensure proper task dependencies
        return Crew(
            agents=[self.editor_agent(), self.research_agent(), self.analyst_agent(), self.writer_agent()],
            tasks=[self.requirements_task(),
                   self.create_brief(),
                   self.research_task(),
                   self.analysis_task(),
                   self.writing_task(),
                   self.approve_article_task()],
            process=Process.sequential,
            verbose=True,
            memory=True,
            chat_llm="gpt-4o-mini",  # Enable crewai chat command
        )
    


# Create the crew instance for CLI usage
crew = AgenticArticleWriter().crew()