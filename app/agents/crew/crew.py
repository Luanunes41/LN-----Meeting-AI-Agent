from crewai import Crew

from .tasks import (
    create_summary_task,
    create_task_extraction_task,
    create_risk_analysis_task
)

def run_meeting_crew(transcript):

    summary_task = create_summary_task(transcript)

    task_task = create_task_extraction_task(transcript)

    risk_task = create_risk_analysis_task(transcript)

    crew = Crew(
        agents=[
            summary_task.agent,
            task_task.agent,
            risk_task.agent
        ],
        tasks=[
            summary_task,
            task_task,
            risk_task
        ],
        verbose=True
    )

    result = crew.kickoff()

    return {
        "summary": summary_task.output.raw,
        "tasks": task_task.output.raw,
        "risks": risk_task.output.raw
    }