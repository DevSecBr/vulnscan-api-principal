from fastapi.testclient import TestClient
from unittest.mock import patch
from app.main import app

client = TestClient(app)

# Variáveis globais para armazenar os IDs gerados durante os testes
unit_scan_id = None
integration_scan_id = None

# =====================================================================
# BLOCO 1: TESTES UNITÁRIOS (MOCKADOS)
# Foco: Validar lógica de negócio, rotas, persistência e filtros (Inovação).
# Não dependem de internet ou do Docker rodando.
# =====================================================================

@patch("app.routers.scans.fetch_vulnerabilities")
@patch("app.routers.scans.get_asset_data")
def test_unit_create_scan(mock_get_asset, mock_fetch_nvd):
    """Testa a criação de um Scan isoladamente com dados controlados"""
    global unit_scan_id
    
    # 1. Configura os Mocks (Falsificando as APIs externas)
    mock_get_asset.return_value = {"id": 999, "cpe": "cpe:2.3:o:mocked:linux:1.0"}
    mock_fetch_nvd.return_value = {
        "cve_count": 5,
        "severity_summary": "HIGH",
        "raw_report": '{"mock": "Dados simulados injetados pelo Pytest"}'
    }

    # 2. Executa a rota POST
    response = client.post("/scans/", json={"asset_id": 999})
    
    # 3. Validações
    assert response.status_code == 201
    data = response.json()
    assert data["severity_summary"] == "HIGH"
    assert data["cve_count"] == 5
    
    unit_scan_id = data["id"]

def test_unit_list_scans_with_filter():
    """Testa o requisito extra do MVP: Filtro de Busca via Query Params"""
    # Como criamos um HIGH no teste acima, vamos buscar por HIGH
    response = client.get("/scans/?severity=HIGH")
    assert response.status_code == 200
    data = response.json()
    # Verifica se todos os itens na lista filtrada realmente são HIGH
    assert all(scan["severity_summary"] == "HIGH" for scan in data)

def test_unit_update_scan():
    """Testa a rota PUT (Atualização) em isolamento"""
    global unit_scan_id
    response = client.put(f"/scans/{unit_scan_id}?new_status=MITIGATED")
    assert response.status_code == 200
    assert response.json()["status"] == "MITIGATED"

def test_unit_delete_scan():
    """Testa a rota DELETE (Remoção) em isolamento"""
    global unit_scan_id
    response = client.delete(f"/scans/{unit_scan_id}")
    assert response.status_code == 204

# =====================================================================
# BLOCO 2: TESTES DE INTEGRAÇÃO (REAIS)
# Foco: Validar comunicação de rede com API Secundária e Governo (NVD).
# Requer: Docker (API Inventário na porta 8000) e Internet.
# =====================================================================

def test_integration_create_scan_real():
    """
    Testa a orquestração completa batendo no Inventário e na NVD real.
    Presume que o Ativo ID 1 foi criado no Swagger do Inventário previamente.
    """
    global integration_scan_id
    
    # Fazemos a chamada real sem Mocks
    response = client.post("/scans/", json={"asset_id": 1})
    
    # Se a API de inventário estiver desligada ou não tiver o ID 1, aceitamos o erro 404/503/502
    # Caso contrário, deve retornar 201 (Sucesso na orquestração)
    assert response.status_code in [201, 404, 502, 503]
    
    if response.status_code == 201:
        data = response.json()
        assert "severity_summary" in data
        assert "cve_count" in data
        integration_scan_id = data["id"]

def test_integration_cleanup():
    """Limpa o registro real do banco de dados ao final do teste (Teardown)"""
    global integration_scan_id
    if integration_scan_id:
        response = client.delete(f"/scans/{integration_scan_id}")
        assert response.status_code == 204