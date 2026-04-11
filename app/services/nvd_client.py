import httpx
import json

async def fetch_vulnerabilities(cpe_name: str) -> dict:
    """
    Consulta a API pública do NVD do governo americano buscando CVEs para um dado software/SO.
    Documentação da API: https://nvd.nist.gov/developers/vulnerabilities
    """
    # Endpoint oficial da versão 2.0 filtrando pelo CPE exato
    url = f"https://services.nvd.nist.gov/rest/json/cves/2.0?cpeName={cpe_name}"
    
    async with httpx.AsyncClient() as client:
        try:
            # Timeout estendido para 15s pois a API do NVD pode ser lenta
            response = await client.get(url, timeout=15.0)
            response.raise_for_status()
            data = response.json()
            
            cves = data.get("vulnerabilities", [])
            cve_count = len(cves)
            
            # Lógica simples de sumarização de severidade para o MVP
            severity_summary = "LOW"
            if cve_count > 10:
                severity_summary = "CRITICAL"
            elif cve_count > 0:
                severity_summary = "HIGH"
                
            return {
                "cve_count": cve_count,
                "severity_summary": severity_summary,
                # Armazenamos uma amostra truncada do JSON bruto para auditoria
                "raw_report": json.dumps(data)[:1000] 
            }
            
        except Exception as e:
            # Fallback seguro: se a API do governo falhar, o nosso sistema não "crasha"
            print(f"[Aviso] Falha ao consultar NVD: {e}")
            return {
                "cve_count": 0,
                "severity_summary": "ERROR_FETCHING_DATA",
                "raw_report": f"Erro de integracao: {str(e)}"
            }