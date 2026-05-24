from app.agents.meeting_agent import process_meeting
with open("transcripts/meeting.txt", "r", encoding="utf-8") as file:
    transcript = file.read()

result = process_meeting(transcript)

print("\nSUMMARY:\n")
print(result.summary)

print("\nTASKS:\n")
print(result.tasks)

print("\nRISKS:\n")
print(result.risks)