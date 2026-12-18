from datetime import datetime
from enum import Enum
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()


class DefectType(str, Enum):
    crack = "crack"
    burnt = "burnt"
    broken = "broken"


class DefectIn(BaseModel):
    type: DefectType
    line: int = Field(ge=1, le=10)
    note: str | None = None


class Defect(DefectIn):
    id: int
    created_at: datetime


defects: list[Defect] = []


@app.get("/")
def home():
    return {"message": "Defect inspection api is running"}


@app.get("/health")
def check_server():
    return {"status": "ok"}


@app.post("/defects", response_model=Defect, status_code=201)
def create_defect(data: DefectIn):
    defect = Defect(
        id=len(defects) + 1,
        created_at=datetime.now(),
        **data.model_dump(),
    )
    defects.append(defect)
    return defect


@app.get("/defects", response_model=list[Defect])
def list_defects():
    return defects
