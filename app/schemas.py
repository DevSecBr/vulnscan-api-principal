from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

# Quando o usuário pede para iniciar um Scan, ele só manda o ID do ativo
class ScanCreate(BaseModel):
    asset_id: int = Field(..., json_schema_extra={"example": 1})

# Quando devolvemos o relatório
class ScanResponse(BaseModel):
    id: int
    asset_id: int
    status: str
    severity_summary: Optional[str] = None
    cve_count: int

    model_config = ConfigDict(from_attributes=True)