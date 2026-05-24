from dotenv import load_dotenv
from openai import OpenAI
import os
import json

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROK_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

def analyze_meeting(transcript):

    prompt = f"""
    Você é um especialista em RevOps.

    Analise a reunião abaixo.

    Retorne APENAS JSON puro.

    NÃO use markdown.
    NÃO use ```json.
    NÃO explique nada.

    Formato obrigatório:

    {{
      "summary": "",
      "next_steps": [],
      "risks": [],
      "tasks": [],
      "sentiment": ""
    }}

    Reunião:
    {transcript}
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    content = response.choices[0].message.content

    content = content.replace("```json", "")
    content = content.replace("```", "")
    content = content.strip()

    return json.loads(content)