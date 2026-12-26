import requests

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.database import engine, Base, get_db
from backend import crud
from backend.schemas import HabitCreate, HabitResponse, HabitUpdate

from backend.ai import ask_qwen

app = FastAPI()

Base.metadata.create_all(bind=engine)

class AIChatRequest(BaseModel):
    message: str

@app.get("/")
def root():
    return {"message": "Habit Tracker API"}


@app.post("/habits", response_model=HabitResponse)
def create_habit(habit: HabitCreate, db: Session = Depends(get_db)):
    return crud.create_habit(db, habit)

@app.get("/habits", response_model=list[HabitResponse])
def get_all_habits(db: Session = Depends(get_db)):
    return crud.get_all(db)

@app.get("/habits/{habit_id}", response_model=HabitResponse)
def get_habit(habit_id: int, db: Session=Depends(get_db)):
    habit = crud.get_by_id(db, habit_id)

    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
    
    return habit

@app.put("/habits/{habit_id}", response_model=HabitResponse)
def update_habit(habit_id: int, habit: HabitUpdate, db: Session = Depends(get_db)):
    updated = crud.update_habit(db, habit_id, habit)

    if not updated:
        raise HTTPException(status_code=404, detail="Habit not found")
    
    return updated

@app.delete("/habits/{habit_id}")
def delete_habit(habit_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_habit(db, habit_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Habit not found")
    
    return {'message': 'Habit deleted successfully'}

@app.post("/ai/chat")
def ai_chat(
    request: AIChatRequest,
    db: Session = Depends(get_db)
):
    habits = crud.get_all(db)

    habits_data = [
        {
            "name": h.name,
            "notes": h.notes,
            "priority": h.priority,
            "frequency": h.frequency,
            "completed": h.completed,
        }
        for h in habits
    ]

    try:
        answer = ask_qwen(request.message, habits_data)
        return {"answer": answer}

    except requests.RequestException as e:
        raise HTTPException(
            status_code=502,
            detail=f"Ошибка обращения к AI API: {e}"
        )
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))