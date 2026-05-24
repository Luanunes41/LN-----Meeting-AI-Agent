from app.services.groq_service import analyze_meeting
from app.models.meeting_response import MeetingResponse

def process_meeting(transcript):

    data = analyze_meeting(transcript)

    validated_response = MeetingResponse(**data)

    return validated_response