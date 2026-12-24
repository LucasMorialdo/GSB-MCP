# GSB-MCP — Servidor MCP para Bioinformática (GSB)

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![MCP](https://img.shields.io/badge/MCP%20SDK-v2%20(MCPServer)-000000)
![httpx](https://img.shields.io/badge/httpx-Async-2C5BB4)
![uv](https://img.shields.io/badge/uv-Package%20Manager-DE5FE9)
![pytest](https://img.shields.io/badge/pytest-13%20tests-0A9EDC?logo=pytest&logoColor=white)

Servidor **Model Context Protocol (MCP)** em **Python** que conecta agentes de IA (como **Claude Desktop**, **Cursor**, **Antigravity** e outros clientes MCP) à API REST **[GSB — Genomics and Species Bioinformatics](https://github.com/LucasMorialdo/genetics-and-species-bioinformatics)**, permitindo consultar espécies, filtrar genomas, classificar tags, executar operações em sequências de DNA (fita reversa complementar DNA/RNA e busca de motivos por RegEx) e comparar resultados de análises genômicas (`JSONB`) em linguagem natural.

---

## Arquitetura

```mermaid
flowchart LR
    Agent["Agente de IA<br/>(Claude / Cursor / Antigravity)"] <-->|"MCP (JSON-RPC via stdio)"| MCP["GSB-MCP<br/>(Python / MCPServer / httpx)"]
    MCP <-->|"HTTP REST + JSON (ProblemDetail)"| API["GSB API<br/>(Java 25 / Spring Boot 4)"]
    API <-->|"JPA + Flyway + JSONB"| DB[("PostgreSQL 19")]
```

### Decisões Técnicas
- **MCP Python SDK v2 (`MCPServer`):** cobre os **3 pilares do protocolo MCP** — **15 Tools**, **1 Resource** (`gsb://estatisticas/resumo`) e **1 Prompt** (`analisar_perfil_patogenos`).
- **Cliente HTTP assíncrono (`httpx.AsyncClient`):** camada `GsbClient` desacoplada do protocolo MCP, removendo automaticamente query params `None` e convertendo erros RFC 7807 (`ProblemDetail` `400`/`404`/`409`) e falhas de rede em mensagens claras (`GsbApiError`) para o agente de IA.
- **Segurança por design:** operações destrutivas (`DELETE` com `ON DELETE CASCADE`) foram intencionalmente omitidas das tools expostas ao agente autônomo, evitando remoções acidentais de genomas e análises.
- **Testes unitários isolados:** suíte com **13 testes** em `pytest` + `pytest-asyncio` + `respx` interceptando requisições HTTP em memória (sem depender da API Java ou do PostgreSQL no ar).

---

## Capacidades Expostas (MCP)

### Tools (`@mcp.tool()`)

| Grupo | Tool | Endpoint GSB consumido |
| :--- | :--- | :--- |
| **Espécies** | `listar_especies` | `GET /api/v1/especies` |
| **Espécies** | `criar_especie` | `POST /api/v1/especies` |
| **Genomas & Tags** | `listar_genomas` | `GET /api/v1/genomas` |
| **Genomas & Tags** | `criar_genoma` | `POST /api/v1/genomas` |
| **Genomas & Tags** | `buscar_genoma` | `GET /api/v1/genomas/{id}` |
| **Genomas & Tags** | `atualizar_status_genoma` | `PATCH /api/v1/genomas/{id}/status` |
| **Genomas & Tags** | `adicionar_tag_genoma` | `POST /api/v1/genomas/{genomaId}/tags` |
| **Sequências & DNA** | `listar_sequencias_genoma` | `GET /api/v1/genomas/{genomaId}/sequencias` |
| **Sequências & DNA** | `criar_sequencia` | `POST /api/v1/genomas/{genomaId}/sequencias` |
| **Sequências & DNA** | `obter_fita_complementar` | `GET /api/v1/sequencias/{id}/fita-complementar` |
| **Sequências & DNA** | `buscar_motivo_dna` | `GET /api/v1/sequencias/{id}/buscar-motivo` |
| **Análises & Estatísticas** | `registrar_analise` | `POST /api/v1/genomas/{genomaId}/analises` |
| **Análises & Estatísticas** | `listar_analises` | `GET /api/v1/analises` |
| **Análises & Estatísticas** | `comparar_analises` | `GET /api/v1/analises/comparativo` |
| **Análises & Estatísticas** | `obter_resumo_acervo` | `GET /api/v1/estatisticas/resumo` |

### Resource (`@mcp.resource`)
- `gsb://estatisticas/resumo` — devolve o resumo consolidado atual do acervo genômico em JSON formatado.

### Prompt (`@mcp.prompt`)
- `analisar_perfil_patogenos(ferramenta="RIPper")` — gera um roteiro estruturado para o agente cruzar o resumo do acervo e o comparativo agregado entre fungos `PATOGENO` e demais estilos de vida.

---

## Pré-requisitos

1. **API REST GSB** rodando (localmente ou via Docker Compose):
   - Repositório: [LucasMorialdo/genetics-and-species-bioinformatics](https://github.com/LucasMorialdo/genetics-and-species-bioinformatics)
   - Por padrão, o servidor MCP aponta para `http://localhost:8080`.
2. **Python 3.12+** e **[`uv`](https://docs.astral.sh/uv/)**.

---

## Instalação e Execução

```bash
# 1. Instale as dependências e o pacote gsb_mcp em ambiente virtual (.venv)
uv sync

# 2. (Opcional) Configure a URL da API GSB se não for http://localhost:8080
cp .env.example .env

# 3. Inicie o servidor MCP (transporte stdio)
uv run gsb-mcp
```

---

## Conectando a um Cliente MCP

Exemplo de configuração para **Claude Desktop**, **Cursor** ou outro cliente compatível com `mcpServers`:

```json
{
  "mcpServers": {
    "gsb-bioinfo": {
      "command": "uv",
      "args": [
        "--directory",
        "/caminho/absoluto/para/GSB-MCP",
        "run",
        "gsb-mcp"
      ],
      "env": {
        "GSB_API_URL": "http://localhost:8080"
      }
    }
  }
}
```

### Exemplos de perguntas para fazer ao agente
- *"Qual o resumo atual do acervo genômico no GSB?"*
- *"Liste os genomas validados com conteúdo GC acima de 50% e tag `patogeno`."*
- *"Busque ocorrências do motivo `ATG[ACGT]{3}TAA` na sequência 1 e gere sua fita reversa complementar de RNA."*
- *"Compare a proporção média afetada das análises feitas com `RIPper` entre espécies patogênicas e sapróbias."*

---

## Testes

```bash
uv run pytest -v
```

Os testes usam `respx` para simular respostas da API GSB (incluindo `ProblemDetail` `404` e erro de conexão `ConnectError`) sem necessidade de subir a API Java ou o banco de dados.

---

## Estrutura do Projeto

```text
GSB-MCP/
├── pyproject.toml           # Dependências e configuração uv / pytest / pyright
├── uv.lock                  # Lockfile reproduzível
├── .env.example             # Exemplo de configuração (GSB_API_URL)
├── src/
│   └── gsb_mcp/
│       ├── __init__.py
│       ├── client.py        # GsbClient (httpx.AsyncClient) + GsbApiError (ProblemDetail)
│       └── server.py        # MCPServer (15 tools, 1 resource, 1 prompt)
└── tests/
    └── test_tools.py        # 13 testes unitários (pytest + respx)
```
