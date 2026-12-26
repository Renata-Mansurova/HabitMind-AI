import requests

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.database import engine, Base, get_db
from backend import crud
from backend.schemas import HabitCreate, HabitResponse, HabitUpdate

from backend.ai import ask_qwen, parse_habit_request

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


@app.post("/ai/add-habit")
def ai_add_habit(request: AIChatRequest, db: Session = Depends(get_db)):
    habits = crud.get_all(db)

    habits_data = [
        {
            "name": h.name,
            "notes": h.notes,
            "priority": h.priority,
            "frequency": h.frequency,
        }
        for h in habits
    ]

    try:
        result = parse_habit_request(request.message, habits_data)

        if not isinstance(result, dict):
            raise HTTPException(status_code=502, detail="Неожиданный ответ AI.")

        action = result.get("action")
        reply = str(result.get("reply") or "Не удалось обработать сообщение.")

        if action != "create_habit":
            return {"answer": reply, "created_habit": None}

        habit_data = result.get("habit")
        if not isinstance(habit_data, dict):
            return {
                "answer": "Не удалось определить привычку. Попробуй уточнить название.",
                "created_habit": None,
            }

        name = str(habit_data.get("name") or "").strip()

        if not name:
            return {
                "answer": "Какую именно привычку добавить? Напиши её название.",
                "created_habit": None,
            }

        existing = next(
            (h for h in habits if h.name.casefold() == name.casefold()),
            None,
        )

        if existing:
            return {
                "answer": f"Привычка «{existing.name}» уже есть в твоём списке.",
                "created_habit": None,
            }

        allowed_priorities = {
            "Очень важно", "Важно", "Средне", "Опционально"
        }

        allowed_frequencies = {
            "Каждый день",
            "По будням",
            "3 раза в неделю",
            "Раз в неделю",
            "По своему графику",
        }

        priority = habit_data.get("priority")
        frequency = habit_data.get("frequency") or "По своему графику"

        if priority not in allowed_priorities:
            priority = None

        if frequency not in allowed_frequencies:
            frequency = "По своему графику"

        payload = HabitCreate(
            name=name,
            notes=habit_data.get("notes"),
            priority=priority,
            frequency=frequency,
        )

        created = crud.create_habit(db, payload)

        created_data = HabitResponse.model_validate(
            created
        ).model_dump(mode="json")

        return {
            "answer": reply or f"Привычка «{name}» добавлена!",
            "created_habit": created_data,
        }

    except requests.RequestException as e:
        raise HTTPException(
            status_code=502,
            detail=f"Ошибка обращения к AI API: {e}",
        )
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))