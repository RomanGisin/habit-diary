from datetime import date
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="Habit Diary API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

habits: dict[str, dict] = {}


class HabitCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str = ""


class Habit(BaseModel):
    id: str
    name: str
    description: str
    created_at: str
    completions: list[str]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/habits", response_model=Habit, status_code=201)
def create_habit(payload: HabitCreate):
    habit_id = str(uuid4())
    habit = {
        "id": habit_id,
        "name": payload.name,
        "description": payload.description,
        "created_at": date.today().isoformat(),
        "completions": [],
    }
    habits[habit_id] = habit
    return habit


@app.get("/habits", response_model=list[Habit])
def list_habits():
    return list(habits.values())


@app.get("/habits/{habit_id}", response_model=Habit)
def get_habit(habit_id: str):
    if habit_id not in habits:
        raise HTTPException(status_code=404, detail="Habit not found")
    return habits[habit_id]


@app.post("/habits/{habit_id}/complete", response_model=Habit)
def complete_habit(habit_id: str):
    if habit_id not in habits:
        raise HTTPException(status_code=404, detail="Habit not found")
    today = date.today().isoformat()
    if today not in habits[habit_id]["completions"]:
        habits[habit_id]["completions"].append(today)
    return habits[habit_id]


@app.delete("/habits/{habit_id}", status_code=204)
def delete_habit(habit_id: str):
    if habit_id not in habits:
        raise HTTPException(status_code=404, detail="Habit not found")
    del habits[habit_id]
