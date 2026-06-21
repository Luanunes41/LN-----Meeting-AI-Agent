import os

import crewai.llms.cache as crewai_cache
from crewai import LLM, Agent
from dotenv import load_dotenv

load_dotenv()

# Groq (via the litellm fallback path) rejects the "cache_breakpoint" marker
# crewai adds to every message - only the native Anthropic adapter strips it.
# Prompt caching is just a cost optimization, so disabling it is safe here.
crewai_cache.mark_cache_breakpoint = lambda message: message

groq_llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    api_key=os.getenv("GROK_API_KEY"),
    temperature=0,
)

summary_agent = Agent(
    role="Meeting Summary Specialist",
    goal="Criar resumos executivos claros",
    backstory="""
    Especialista em resumir reuniões comerciais
    e destacar os principais pontos.
    """,
    llm=groq_llm,
    verbose=True
)

task_agent = Agent(
    role="Task Extraction Specialist",
    goal="Extrair tarefas operacionais da reunião",
    backstory="""
    Especialista em identificar próximos passos,
    tarefas e ações operacionais.
    """,
    llm=groq_llm,
    verbose=True
)

risk_agent = Agent(
    role="Risk Analysis Specialist",
    goal="Identificar riscos comerciais e operacionais",
    backstory="""
    Especialista em detectar riscos,
    gargalos e problemas operacionais.
    """,
    llm=groq_llm,
    verbose=True
)