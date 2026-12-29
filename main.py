from datetime import datetime                     # type for created_at
from enum import Enum                             # fixed list of defect types

from fastapi import Depends, FastAPI, HTTPException   # Depends = hands each endpoint a database session
from pydantic import BaseModel, ConfigDict, Field     # ConfigDict = model settings
from sqlalchemy import func, select               # func = SQL functions (NOW, COUNT); select = build queries
from sqlalchemy.orm import Mapped, Session, mapped_column   # tools to describe table columns

from database import Base, engine, get_db         # your connection setup from database.py

app = FastAPI()                                   # the web app


class DefectType(str, Enum):                      # allowed defect types
    crack = "crack"
    burnt = "burnt"
    broken = "broken"


class DefectRow(Base):                            # the "defects" TABLE in PostgreSQL
    __tablename__ = "defects"                     # the table you created in Part 4a
    id: Mapped[int] = mapped_column(primary_key=True)        # auto-increasing id
    type: Mapped[str]                             # required text
    line: Mapped[int]                             # required number
    note: Mapped[str | None]                      # optional text
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())   # filled by the database


Base.metadata.create_all(engine)                  # create missing tables (yours exists, so it's skipped)


class DefectIn(BaseModel):                        # what the inspector sends
    type: DefectType
    line: int = Field(ge=1, le=10)
    note: str | None = None


class Defect(DefectIn):                           # what we send back
    model_config = ConfigDict(from_attributes=True)   # lets Pydantic read a database row object
    id: int
    created_at: datetime


@app.get("/")
def home():
    return {"message": "Defect inspection API is running"}


@app.get("/health")
def check_server():
    return {"status": "ok"}


@app.post("/defects", response_model=Defect, status_code=201)
def create_defect(data: DefectIn, db: Session = Depends(get_db)):   # FastAPI opens a session and passes it in as db
    row = DefectRow(type=data.type.value, line=data.line, note=data.note)   # build a row from the checked data
    db.add(row)                                   # stage it
    db.commit()                                   # save it for real
    db.refresh(row)                               # reload to get the database-made id and time
    return row


@app.get("/defects", response_model=list[Defect])
def list_defects(db: Session = Depends(get_db)):
    return db.scalars(select(DefectRow)).all()    # SELECT * FROM defects


@app.get("/defects/{defect_id}", response_model=Defect)
def get_defect(defect_id: int, db: Session = Depends(get_db)):
    row = db.get(DefectRow, defect_id)            # find by primary key
    if row is None:
        raise HTTPException(status_code=404, detail="Defect not found")
    return row


@app.get("/stats")
def get_stats(db: Session = Depends(get_db)) -> dict[str, int]:
    results = db.execute(
        select(DefectRow.type, func.count()).group_by(DefectRow.type)   # SELECT type, COUNT(*) ... GROUP BY type
    ).all()
    counts = {}
    for defect_type, count in results:            # your loop: copy each (type, count) pair
        counts[defect_type] = count
    return counts