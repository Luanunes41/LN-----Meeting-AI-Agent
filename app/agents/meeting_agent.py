from app.agents.crew.crew import run_meeting_crew
from app.models.meeting_response import MeetingResponse

def process_meeting(transcript):

    data = run_meeting_crew(transcript)

    validated_response = MeetingResponse(**data)

    return validated_response