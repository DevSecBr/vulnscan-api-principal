from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models import Scan
from app.schemas import ScanCreate, ScanResponse
from app.services.inventory_client import get_asset_data
from app.services.nvd_client import fetch_vulnerabilities

router = APIRouter(
    prefix="/scans",
    tags=["Vulnerability Scans"]
)

# 1. Rota POST: O ORQUESTRADOR EM AÇÃO
@router.post("/", response_model=ScanResponse, status_code=status.HTTP_201_CREATED)
async def create_scan(scan_in: ScanCreate, db: Session = Depends(get_db)):
    # PASSO 1: Bate na API Secundária para pegar os dados do Ativo
    asset_data = await get_asset_data(scan_in.asset_id)
    cpe_name = asset_data.get("cpe")
    
    if not cpe_name:
        raise HTTPException(status_code=400, detail="Ativo não possui um CPE válido cadastrado.")

    # PASSO 2: Bate na API Externa (NVD) para buscar vulnerabilidades
    nvd_data = await fetch_vulnerabilities(cpe_name)

    # PASSO 3: Consolida os dados e salva no banco da API Principal
    new_scan = Scan(
        asset_id=scan_in.asset_id,
        status="COMPLETED",
        severity_summary=nvd_data["severity_summary"],
        cve_count=nvd_data["cve_count"],
        raw_report=nvd_data["raw_report"]
    )
    
    db.add(new_scan)
    db.commit()
    db.refresh(new_scan)
    return new_scan

# 2. Rota GET: Listagem com Inovação (Filtro por Severidade)
@router.get("/", response_model=List[ScanResponse])
def list_scans(
    severity: Optional[str] = Query(None, description="Filtre por: CRITICAL, HIGH, LOW"),
    db: Session = Depends(get_db)
):
    query = db.query(Scan)
    if severity:
        query = query.filter(Scan.severity_summary == severity.upper())
    return query.all()

# 3. Rota PUT: Atualização manual de status
@router.put("/{scan_id}", response_model=ScanResponse)
def update_scan_status(scan_id: int, new_status: str = Query(..., examples=["MITIGATED"]), db: Session = Depends(get_db)):
    db_scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not db_scan:
        raise HTTPException(status_code=404, detail="Scan não encontrado.")

    db_scan.status = new_status
    db.commit()
    db.refresh(db_scan)
    return db_scan

# 4. Rota DELETE: Remoção de um relatório
@router.delete("/{scan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scan(scan_id: int, db: Session = Depends(get_db)):
    db_scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not db_scan:
        raise HTTPException(status_code=404, detail="Scan não encontrado.")

    db.delete(db_scan)
    db.commit()
    return