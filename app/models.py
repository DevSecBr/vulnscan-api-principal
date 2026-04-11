from sqlalchemy import Column, Integer, String, Text
from app.database import Base

class Scan(Base):
    __tablename__ = "scans"

    id = Column(Integer, primary_key=True, index=True)
    asset_id = Column(Integer, nullable=False, index=True) # Referência ao ativo da API Secundária
    status = Column(String, default="PENDING") # PENDING, COMPLETED, FAILED
    severity_summary = Column(String, nullable=True) # Ex: CRITICAL, HIGH, MEDIUM, LOW
    cve_count = Column(Integer, default=0) # Quantidade de vulnerabilidades encontradas
    raw_report = Column(Text, nullable=True) # Armazena o JSON bruto vindo do NVD