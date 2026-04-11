import httpx
from fastapi import HTTPException
import os

INVENTORY_API_URL = os.getenv("INVENTORY_API_URL", "http://localhost:8000/assets")

async def get_asset_data(asset_id: int) -> dict:
    """
    Busca os detalhes de um ativo na API Secundária (Inventário).
    Para respeitar o limite de 4 rotas do MVP no microsserviço, 
    consumimos a lista completa (GET /) e filtramos o ID localmente.
    """
    # Garante a formatação correta da URL para evitar redirecionamentos
    url = f"{INVENTORY_API_URL}/" if not INVENTORY_API_URL.endswith('/') else INVENTORY_API_URL
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url)
            response.raise_for_status()
            assets = response.json()
            
            # Filtra o ativo desejado em memória
            for asset in assets:
                if asset["id"] == asset_id:
                    return asset
                    
            # Se o ID não for encontrado no loop
            raise HTTPException(status_code=404, detail=f"Ativo ID {asset_id} não encontrado no Inventário.")
            
        except httpx.HTTPStatusError as e:
            # Captura erros 4xx/5xx devolvidos pela API Secundária
            raise HTTPException(
                status_code=502, 
                detail=f"Falha na comunicação com o Inventário. Status: {e.response.status_code}"
            )
        except httpx.RequestError as e:
            # Captura erros de rede (container offline)
            raise HTTPException(
                status_code=503, 
                detail=f"API de Inventário parece estar offline: {str(e)}"
            )