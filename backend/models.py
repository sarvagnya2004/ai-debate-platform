from typing import List

from pydantic import BaseModel


class DebateRequest(BaseModel):
    topic: str
    position1: str
    position2: str
    rounds: int = 3
    api_key: str


class Argument(BaseModel):
    agent: str
    text: str
    round: int


class DebateResponse(BaseModel):
    history: List[Argument]
    status: str
    total_rounds: int


class SummaryRequest(BaseModel):
    topic: str
    position1: str
    position2: str
    transcript: str
    api_key: str


class SummaryResponse(BaseModel):
    summary: str
    status: str


class HealthResponse(BaseModel):
    status: str
    message: str