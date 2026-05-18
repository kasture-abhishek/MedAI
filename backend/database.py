"""
MedAI — xlsx Database Loader
Loads all 3 disease databases from Excel files into memory at startup.
"""
import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict
import openpyxl

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent.parent  # project root (rare-disease-finder/)

DB_FILES = {
    "ortho":  BASE_DIR / "RARE_DISEASE_DATABASE.xlsx",
    "gastro": BASE_DIR / "gi diseases reference.xlsx",
    "md":     BASE_DIR / "GYNECOLOGY_DATABASE_v2.xlsx",
}


# ── Unified Disease Record ─────────────────────────────────────────────────────
@dataclass
class DiseaseRecord:
    disease_name: str
    category: str
    age_group: str
    s1: str          # 1st line symptoms
    s2: str          # 2nd line symptoms
    s3: str          # 3rd line symptoms
    confirmatory_tests: str
    drugs: str
    dept: str        # which department pool this belongs to

    @property
    def full_symptom_text(self) -> str:
        """Concatenated symptom text used for similarity matching."""
        parts = [self.s1, self.s2, self.s3]
        return " ".join(p for p in parts if p)

    @property
    def search_corpus(self) -> str:
        """Full searchable text including disease name and category."""
        return f"{self.disease_name} {self.category} {self.full_symptom_text}"


# ── In-memory store ────────────────────────────────────────────────────────────
_DISEASE_DB: Dict[str, List[DiseaseRecord]] = {
    "ortho": [],
    "gastro": [],
    "md": [],
}


def _safe(val) -> str:
    """Convert cell value to clean string."""
    if val is None:
        return ""
    return str(val).strip()


# ── Loaders ────────────────────────────────────────────────────────────────────

def _load_ortho():
    """Load RARE_DISEASE_DATABASE.xlsx (Orthopedic / Rheumatology)."""
    wb = openpyxl.load_workbook(DB_FILES["ortho"], read_only=True, data_only=True)

    # Build drugs map from 'Tests and Drugs' sheet
    ws_td = wb["Tests and Drugs"]
    drugs_map: Dict[str, str] = {}
    for row in ws_td.iter_rows(min_row=3, values_only=True):
        if row[1]:
            drugs_map[_safe(row[1])] = _safe(row[4])

    # Load master database
    ws = wb["Master Database"]
    records = []
    for row in ws.iter_rows(min_row=3, values_only=True):
        if not row[1]:
            continue
        name = _safe(row[1])
        records.append(DiseaseRecord(
            disease_name=name,
            category=_safe(row[2]),
            age_group=_safe(row[3]),
            s1=_safe(row[4]),
            s2=_safe(row[5]),
            s3=_safe(row[6]),
            confirmatory_tests=_safe(row[7]),
            drugs=drugs_map.get(name, ""),
            dept="ortho",
        ))
    wb.close()
    return records


def _load_gastro():
    """Load 'gi diseases reference.xlsx' (Gastroenterology)."""
    wb = openpyxl.load_workbook(DB_FILES["gastro"], read_only=True, data_only=True)

    # Tests & Drugs sheet — cols: [None, #, Disease, Tests, Drugs] (0-based)
    ws_td = wb["Tests & Drugs"]
    tests_map: Dict[str, str] = {}
    drugs_map: Dict[str, str] = {}
    for row in ws_td.iter_rows(min_row=5, values_only=True):
        if row[2]:  # col index 2 = Disease name
            name = _safe(row[2])
            tests_map[name] = _safe(row[3])
            drugs_map[name] = _safe(row[4])

    # Overview sheet — cols: [#, Disease, Age Group, Category, s1, s2, s3]
    ws = wb["Overview"]
    records = []
    for row in ws.iter_rows(min_row=5, values_only=True):
        if not row[1]:
            continue
        name = _safe(row[1])
        records.append(DiseaseRecord(
            disease_name=name,
            category=_safe(row[3]),
            age_group=_safe(row[2]),
            s1=_safe(row[4]),
            s2=_safe(row[5]),
            s3=_safe(row[6]),
            confirmatory_tests=tests_map.get(name, ""),
            drugs=drugs_map.get(name, ""),
            dept="gastro",
        ))
    wb.close()
    return records


def _load_gyneco():
    """Load GYNECOLOGY_DATABASE_v2.xlsx (Gynecology / MD Physician)."""
    wb = openpyxl.load_workbook(DB_FILES["md"], read_only=True, data_only=True)

    # Tests and Drugs sheet — row[1]=sno, row[1]=name, row[2]=cat, row[3]=tests, row[4]=drugs
    ws_td = wb["Tests and Drugs"]
    tests_map: Dict[str, str] = {}
    drugs_map: Dict[str, str] = {}
    for row in ws_td.iter_rows(min_row=3, values_only=True):
        if len(row) > 1 and row[1]:
            name = _safe(row[1])
            tests_map[name] = _safe(row[3]) if len(row) > 3 else ""
            drugs_map[name] = _safe(row[4]) if len(row) > 4 else ""

    # Age from Quick Summary sheet
    ws_qs = wb["Quick Summary"]
    age_map: Dict[str, str] = {}
    for row in ws_qs.iter_rows(min_row=3, values_only=True):
        if len(row) > 1 and row[1]:
            age_map[_safe(row[1])] = _safe(row[3]) if len(row) > 3 else ""

    # Symptoms by Line — row[0]=sno, row[1]=name, row[2]=cat, row[3]=s1, row[4]=s2, row[5]=s3
    ws = wb["Symptoms by Line"]
    records = []
    for row in ws.iter_rows(min_row=3, values_only=True):
        if len(row) <= 1 or not row[1]:
            continue
        name = _safe(row[1])
        records.append(DiseaseRecord(
            disease_name=name,
            category=_safe(row[2]) if len(row) > 2 else "",
            age_group=age_map.get(name, ""),
            s1=_safe(row[3]) if len(row) > 3 else "",
            s2=_safe(row[4]) if len(row) > 4 else "",
            s3=_safe(row[5]) if len(row) > 5 else "",
            confirmatory_tests=tests_map.get(name, ""),
            drugs=drugs_map.get(name, ""),
            dept="md",
        ))
    wb.close()
    return records


# ── Public API ─────────────────────────────────────────────────────────────────

def load_all_databases() -> Dict[str, int]:
    """
    Load all xlsx databases into _DISEASE_DB.
    Returns a dict of {dept: count} for stats.
    """
    _DISEASE_DB["ortho"] = _load_ortho()
    _DISEASE_DB["gastro"] = _load_gastro()
    _DISEASE_DB["md"] = _load_gyneco()

    counts = {dept: len(records) for dept, records in _DISEASE_DB.items()}
    total = sum(counts.values())
    print(f"[MedAI DB] Loaded {total} diseases: {counts}")
    return counts


def get_diseases(dept: str) -> List[DiseaseRecord]:
    """Return all disease records for a department."""
    return _DISEASE_DB.get(dept, [])


def get_all_diseases() -> List[DiseaseRecord]:
    """Return all disease records across all departments."""
    return [r for records in _DISEASE_DB.values() for r in records]


def get_db_stats() -> dict:
    """Return current database statistics."""
    counts = {dept: len(records) for dept, records in _DISEASE_DB.items()}
    return {
        "ortho_count": counts.get("ortho", 0),
        "gastro_count": counts.get("gastro", 0),
        "md_count": counts.get("md", 0),
        "total": sum(counts.values()),
        "files": [str(p.name) for p in DB_FILES.values()],
    }
