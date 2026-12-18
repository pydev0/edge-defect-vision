from datetime import datetime
from enum import Enum

from fastapi import FastAPI,HTTPException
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

@app.get("/defects/{defect_id}", response_model=Defect)   # {defect_id} is a placeholder filled from the URL, e.g. /defects/2
def get_defect(defect_id: int):                             # ": int" means /defects/abc gets a 422 automatically
    for defect in defects:                                  # go through every saved defect one by one
        if defect.id == defect_id:                          # is this the one we're looking for?
            return defect                                   # yes: send it back and stop
    raise HTTPException(status_code=404, detail="Defect not found")   # loop ended with no match: send a 404

@app.get("/stats")
def get_stats() -> dict[str,int]:
    counts={}
    for defect in defects:
        key=defect.type.value
        counts[key]=counts.get(key,0)+1
    return counts