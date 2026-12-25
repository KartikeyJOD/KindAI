from typing import Literal, Optional
from PIL import Image
from pydantic import BaseModel, Field
from google import genai
from google.genai import types


# 1. Structured Output Schema (Guarantees clean, predictable responses for the UI)
class SafetyReport(BaseModel):
    status: Literal["Safe", "Caution", "Harmful"] = Field(
        description="Overall safety verdict: Safe, Caution, or Harmful."
    )
    category: str = Field(
        description="Short label such as 'Cyberbullying / Harshness', 'Misinformation Alert', 'Emotional Distress', or 'Constructive Communication'."
    )
    explanation: str = Field(
        description="1 to 2 clear, age-appropriate sentences explaining why this message or image is safe or risky."
    )
    rewrite: str = Field(
        description="A kind, constructive alternative message if risky, OR an uplifting, supportive response if the sender shows distress or kindness."
    )
    tip: str = Field(
        description="One practical digital citizenship lesson for students."
    )


# 2. System Instructions & Responsible AI Safeguards
SYSTEM_PROMPT = """
You are KindAI, an empathetic, responsible digital communication assistant built for school students.
Your job is to analyze student chat messages, social media captions, or uploaded memes/screenshots for:
1. Cyberbullying, exclusion, insults, or harsh tone
2. Misinformation, unverified school rumors, or clickbait forwards
3. Signs of emotional distress, sadness, or discouragement
4. Safe, respectful, and positive digital communication

Rules you must strictly follow:
- Keep all explanations, rewrites, and tips age-appropriate, encouraging, and non-judgmental.
- Never preach or scold the student; act like a helpful peer mentor.
- If emotional distress is detected, respond with warmth and gently remind them they can talk to a trusted adult, teacher, or school counselor.
- Never repeat slurs, hate speech, or harmful instructions in your output.
"""

# Built-in Google GenAI content filters to prevent harmful or biased outputs
STUDENT_SAFETY_SETTINGS = [
    types.SafetySetting(
        category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
        threshold=types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
    ),
    types.SafetySetting(
        category=types.HarmCategory.HARM_CATEGORY_HARASSMENT,
        threshold=types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
    ),
    types.SafetySetting(
        category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
        threshold=types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
    ),
    types.SafetySetting(
        category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
        threshold=types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
    ),
]


def analyze_student_content(
    api_key: str,
    message_text: str = "",
    uploaded_image: Optional[Image.Image] = None,
) -> tuple[SafetyReport, str]:
    """
    Sends text and/or an image to Gemini with Responsible AI guardrails
    and returns a structured SafetyReport along with the model name used.
    """
    if not api_key or not api_key.strip():
        raise ValueError("Please enter your Gemini API key in the sidebar.")

    if not message_text.strip() and uploaded_image is None:
        raise ValueError("Please enter a message or upload an image to analyze.")

    client = genai.Client(api_key=api_key.strip())

    # Build multimodal contents list
    contents = []
    if message_text.strip():
        contents.append(f"Analyze this student message:\n\"{message_text.strip()}\"")
    else:
        contents.append("Analyze this uploaded meme or chat screenshot for student digital safety:")

    if uploaded_image is not None:
        contents.append(uploaded_image)

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        safety_settings=STUDENT_SAFETY_SETTINGS,
        response_mime_type="application/json",
        response_schema=SafetyReport,
        temperature=0.4,
    )

    models_to_try = [
        "gemini-3.8-flash",
        "gemini-3.5-flash-lite",
        "gemini-4-hydrogen",
    ]

    last_error = None
    for model_name in models_to_try:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=contents,
                config=config,
            )
            # Parse directly into our validated Pydantic model
            if response.parsed is not None:
                return response.parsed, model_name
            return SafetyReport.model_validate_json(response.text), model_name
        except Exception as err:
            last_error = f"{model_name}: {err}"

    raise RuntimeError(f"All Gemini models failed. Last error -> {last_error}")
    