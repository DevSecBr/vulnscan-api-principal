# VulnScan Orchestrator - API Principal (Gateway de Ameaças)

## Descrição do Projeto

Esta aplicação atua como o orquestrador central dentro da arquitetura do VulnScan Orchestrator. É uma API RESTful desenvolvida em FastAPI responsável por receber solicitações de varredura de vulnerabilidades, cruzando dados internos de infraestrutura com inteligência de ameaças globais, persistindo os relatórios em um banco SQLite.

Este componente cumpre o papel de "API Principal" exigido no **Cenário 2** dos requisitos arquiteturais do projeto. Ele atua como um Gateway que se comunica com uma API Secundária (para descobrir o sistema operacional do ativo) e com um serviço externo (National Vulnerability Database - NVD/NIST) para buscar as falhas de segurança.

## Arquitetura e Fluxograma (Cenário 2)

O diagrama abaixo ilustra o fluxo de orquestração de microsserviços e consumo da API governamental externa:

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

## Tecnologias Utilizadas

* Python 3.13
* FastAPI
* HTTPX (Requisições Assíncronas Externas)
* SQLAlchemy (SQLite)
* Pydantic V2
* Docker Compose & Pytest

## Instruções de Instalação e Execução

A maneira homologada e recomendada de executar esta arquitetura completa é através de containers utilizando o Docker Compose.

### Pré-requisitos

* Docker Desktop ou Docker Engine instalado e em execução na máquina hospedeira.
* Os repositórios da API Principal e da API Secundária devem estar clonados na mesma pasta "pai" (lado a lado).

### Passo a Passo (Via Docker Compose)

1. **Clone os repositórios e acesse o diretório principal:**
   ```bash
   git clone <URL_DO_REPOSITORIO_SECUNDARIO> vulnscan-api-secundaria
   git clone <URL_DO_SEU_REPOSITORIO_PRINCIPAL> vulnscan-api-principal
   cd vulnscan-api-principal
   ```

2. **Suba a infraestrutura completa:**
   Na raiz do repositório da API Principal, execute o comando abaixo para realizar o build e iniciar as duas APIs na mesma rede virtual, rodando em segundo plano:
   ```bash
   docker-compose up --build -d
   ```

3. **Acesse as aplicações e a Documentação:**
   * **Swagger UI (Orquestrador - API Principal):** [http://localhost:8001/docs](http://localhost:8001/docs)
   * **Swagger UI (Inventário - API Secundária):** [http://localhost:8000/docs](http://localhost:8000/docs)

### Testes Locais (Desenvolvimento)

Para rodar a suíte híbrida de testes automatizados (Testes Unitários com Mocks e Testes de Integração de Rede) localmente em seu ambiente virtual:
```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
pytest -v test_main.py
```
*(Nota: Para que o teste de integração passe com sucesso, a infraestrutura via `docker-compose` deve estar em execução).*