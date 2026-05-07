from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pymongo import MongoClient
from datetime import datetime
import os
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

MONGO_URI = os.getenv("MONGO_URI")

client = MongoClient(MONGO_URI)
db = client["survey_app"]
responses = db["responses"]


QUESTIONS = [
    "When you open social media today, what do you actually see vs what do you WANT to see?",
    "What percentage of your feed is people you actually know?",
    "What percentage of what you see feels real to you?",
    "Have you noticed AI-generated content creeping in?",
    "Does it bother you or have you just accepted it?",
    "Do you edit your photos before posting?",
    "How long does it take? Do you overthink what to post?",
    "Has posting become exhausting?",
    "If you could design social media from scratch, what would be different? What would you keep? What would you throw out entirely?",
]


class SurveyResponse(BaseModel):
    name: str
    email: str
    question_1: str
    question_2: str
    question_3: str
    question_4: str
    question_5: str
    question_6: str
    question_7: str
    question_8: str
    question_9: str


@app.get("/")
def home():
    return {"message": "Survey API is running"}


@app.get("/questions")
def get_questions():
    return {"questions": QUESTIONS}


@app.post("/submit-survey")
def submit_survey(response: SurveyResponse):
    try:
        data = response.dict()
        answers = [
            {"question": QUESTIONS[i], "response": data[f"question_{i+1}"]}
            for i in range(9)
        ]
        doc = {
            "name": data["name"],
            "email": data["email"],
            "answers": answers,
            "submitted_at": datetime.utcnow(),
        }
        result = responses.insert_one(doc)
        return {"message": "Saved", "id": str(result.inserted_id)}
    except Exception as e:
        raise HTTPException(500, str(e))