"""
MedAI — Pydantic request/response models
"""
from pydantic import BaseModel
from typing import List, Optional


class DiagnosisRequest(BaseModel):
    department: str          # "ortho" | "gastro" | "md"
    age: str                 # e.g. "20-40 yrs (Young Adult)"
    gender: str              # "Male" | "Female" | "Other"
    s1: str                  # 1st line symptoms
    s2: Optional[str] = ""   # 2nd line symptoms
    s3: Optional[str] = ""   # 3rd line symptoms


class ConfirmatoryTest(BaseModel):
    name: str
    finding: str
    priority: str   # "gold" | "first" | "support"


class DiseaseMatch(BaseModel):
    disease_name: str
    category: str
    confidence: int
    confidence_label: str   # "high" | "moderate" | "low"
    reasoning: str
    confirmatory_tests_raw: str
    drugs_raw: str
    age_group: str


class QueryInfo(BaseModel):
    dept: str
    total_searched: int
    latency_ms: float
    database_source: str


class DiagnosisResponse(BaseModel):
    query_info: QueryInfo
    top_matches: List[DiseaseMatch]
