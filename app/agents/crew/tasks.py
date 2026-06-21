from crewai import Task
from .agents import (
    summary_agent,
    task_agent,
    risk_agent
)

JSON_INSTRUCTIONS = """
Retorne APENAS JSON puro.
NÃO use markdown.
NÃO use ```json.
NÃO explique nada.
"""

def create_summary_task(transcript):

    return Task(
        description=f"""
        Crie um resumo executivo da reunião abaixo e avalie o sentimento geral da conversa.

        {JSON_INSTRUCTIONS}

        Formato obrigatório:
        {{
          "summary": "",
          "sentiment": ""
        }}

        Reunião:
        {transcript}
        """,
        expected_output='JSON com as chaves "summary" e "sentiment"',
        agent=summary_agent
    )

def create_task_extraction_task(transcript):

    return Task(
        description=f"""
        Identifique os próximos passos (next_steps) e as tarefas operacionais (tasks)
        da reunião abaixo.

        {JSON_INSTRUCTIONS}

        Formato obrigatório:
        {{
          "next_steps": [],
          "tasks": []
        }}

        Reunião:
        {transcript}
        """,
        expected_output='JSON com as chaves "next_steps" e "tasks", cada uma uma lista de strings',
        agent=task_agent
    )

def create_risk_analysis_task(transcript):

    return Task(
        description=f"""
        Identifique riscos, gargalos e problemas da reunião abaixo.

        {JSON_INSTRUCTIONS}

        Formato obrigatório:
        {{
          "risks": []
        }}

        Reunião:
        {transcript}
        """,
        expected_output='JSON com a chave "risks", uma lista de strings',
        agent=risk_agent
    )
