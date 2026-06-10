from groq import Groq
from app.agent.config import API_KEY, MODEL, MAX_TOKENS
from dotenv import load_dotenv
import os
from app.prompts import EXTRACT_CANDIDATE_DETAILS
import json


client = Groq(api_key=API_KEY)


def analyze_resume(text: str) -> str:
    """
    Function to analyze the extracted text from a resume using OpenAI's API.
    """
    prompt=EXTRACT_CANDIDATE_DETAILS.format(resume_text=text)
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=MAX_TOKENS
        )
        print("Response from Resume Extractor Agent:", response.choices[0].message.content)
        return response.choices[0].message.content
    except Exception as e:
        return {"error": str(e)}