from fastapi import FastAPI
from app.database import engine, Base
from app.routers import scans

# Cria as tabelas no banco de dados SQLite da API Principal
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Threat Intelligence Gateway - VulnScan",
    description="API Principal. Orquestra a varredura de vulnerabilidades cruzando dados do Inventário com o NVD (Governo EUA).",
    version="1.0.0"
)

# Registra o roteador de Scans
app.include_router(scans.router)

@app.get("/")
def root():
    return {"message": "Gateway de Orquestração Operacional. Acesse /docs para visualizar o Swagger."}