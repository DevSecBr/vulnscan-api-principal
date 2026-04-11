import httpx
from fastapi import HTTPException
import os

# Em ambiente Docker, 'api-inventario' será o nome do container. 
# Localmente, usamos localhost.
INVENTORY_API_URL = os.getenv("INVENTORY_API_URL", "http://localhost:8000/assets")

async def get_asset_data(asset_id: int) -> dict:
    """
    Busca os detalhes de um ativo na API Secundária (Inventário).
    """
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{INVENTORY_API_URL}/{asset_id}")
            
            if response.status_code == 404:
                raise HTTPException(status_code=404, detail="Ativo não encontrado no Inventário.")
            
            response.raise_for_status()
            return response.json()
            
        except httpx.RequestError as e:
            # Captura erros de conexão (ex: API secundária fora do ar)
            raise HTTPException(
                status_code=503, 
                detail=f"Erro de comunicação com a API de Inventário: {str(e)}"
            )