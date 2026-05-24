from crewai import Task
from .agents import (
    summary_agent,
    task_agent,
    risk_agent
)

def create_summary_task(transcript):

    return Task(
        description=f"""
        Crie um resumo executivo da reunião abaixo.

        Reunião:
        {transcript}
        """,
        expected_output="Resumo executivo da reunião",
        agent=summary_agent
    )

def create_task_extraction_task(transcript):

    return Task(
        description=f"""
        Identifique todas as tarefas,
        ações e próximos passos da reunião.

        Reunião:
        {transcript}
        """,
        expected_output="Lista de tarefas da reunião",
        agent=task_agent
    )

def create_risk_analysis_task(transcript):

    return Task(
        description=f"""
        Identifique riscos,
        gargalos e problemas da reunião.

        Reunião:
        {transcript}
        """,
        expected_output="Lista de riscos encontrados",
        agent=risk_agent
    )