import json

from crewai import Crew

from .tasks import (
    create_summary_task,
    create_task_extraction_task,
    create_risk_analysis_task
)


def _parse_json_output(raw):
    cleaned = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(cleaned)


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

    crew.kickoff()

    summary_data = _parse_json_output(summary_task.output.raw)
    task_data = _parse_json_output(task_task.output.raw)
    risk_data = _parse_json_output(risk_task.output.raw)

    return {
        "summary": summary_data["summary"],
        "sentiment": summary_data["sentiment"],
        "next_steps": task_data["next_steps"],
        "tasks": task_data["tasks"],
        "risks": risk_data["risks"],
    }
