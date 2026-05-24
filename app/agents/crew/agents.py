from crewai import Agent

summary_agent = Agent(
    role="Meeting Summary Specialist",
    goal="Criar resumos executivos claros",
    backstory="""
    Especialista em resumir reuniões comerciais
    e destacar os principais pontos.
    """,
    verbose=True
)

task_agent = Agent(
    role="Task Extraction Specialist",
    goal="Extrair tarefas operacionais da reunião",
    backstory="""
    Especialista em identificar próximos passos,
    tarefas e ações operacionais.
    """,
    verbose=True
)

risk_agent = Agent(
    role="Risk Analysis Specialist",
    goal="Identificar riscos comerciais e operacionais",
    backstory="""
    Especialista em detectar riscos,
    gargalos e problemas operacionais.
    """,
    verbose=True
)