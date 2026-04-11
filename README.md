# VulnScan Orchestrator - API Principal (Gateway de Ameaças)

## Descrição do Projeto
O **VulnScan** é um orquestrador focado em Cybersegurança. Esta aplicação atua como a API Principal do sistema, cumprindo estritamente os requisitos do **Cenário 2**. O Orquestrador recebe um ID de ativo, busca o sistema operacional deste ativo na API Secundária (Inventário) e, de forma autônoma, consulta o Governo Americano (NVD/NIST) para descobrir vulnerabilidades globais, consolidando um relatório de inteligência.

## 🏗️ Arquitetura e Fluxograma (Cenário 2)

O diagrama abaixo ilustra o fluxo de orquestração de microsserviços e consumo de API externa.

```mermaid
graph TD
    A[Usuário / Frontend] -->|1. POST /scans/| B(API Principal: Porta 8001)
    
    subgraph Rede Docker Interna
        B -->|2. GET /assets/| C(API Secundária: Porta 8000)
        C -.->|3. Retorna o CPE| B
    end

    subgraph Internet
        B -->|4. GET /cves/2.0| D[Governo EUA: API NVD]
        D -.->|5. Retorna CVEs| B
    end

    B -->|6. Salva Relatório| E[(SQLite: orchestrator.db)]
```

## Tecnologias e Inovação
* **Stack:** Python 3.13, FastAPI, HTTPX (Requisições Assíncronas), SQLite e Pytest.
* **Inovação Aplicada:** Fuga de cenários comuns (e-commerce/CEP) com foco em domínio de segurança, resiliência contra falhas de APIs externas (Mocking de Fallback) e filtros via Query Params (`GET /scans/?severity=CRITICAL`).
* **Qualidade:** Código coberto por Suíte Híbrida de Testes (Unitários e Integração de Rede).

## Executando a Aplicação

A arquitetura completa é orquestrada via Docker Compose. As duas APIs precisam estar na mesma pasta "pai" no seu computador.

```bash
# Sobe a arquitetura (API Principal + API Secundária)
docker-compose up --build -d

# Executa os Testes Automatizados
pytest -v test_main.py
```
* **Swagger Principal:** `http://localhost:8001/docs`
* **Swagger Inventário:** `http://localhost:8000/docs`