import json

import httpx
import pytest
import respx

from gsb_mcp import server
from gsb_mcp.client import GsbApiError

BASE_URL = "http://localhost:8080"
OK = 200
CREATED = 201
RESOURCE_NOT_FOUND = 404
BAD_REQUEST = 400

def genoma_exemplo() -> dict:
    return {
        "id": 1,
        "especieId": 1,
        "especieNomeCientifico": "Acochyta koolunga",
        "tags": [],
        "codigoAcesso": "GCA_000149955.2",
        "tamanhoBp": 38_500_00,
        "conteudoGcPercent": 51.25,
        "n50bp": 385_000,
        "quantidadeContigs": 500,
        "anoPublicacao": 2026,
        "fonte": "NCBI",
        "status": "BRUTO"
    }

def fita_complementar_response_exemplo_rna() -> dict:
    return {
        "sequenciaId": 1,
        "identificador": "contig_01",
        "paraRna": True,
        "sequenciaOriginal": "ATGAATTCGG",
        "fitaComplementar": "CCGAAUUCAU",
        "tamanhoBp": 10,
        "conteudoGcPercent": 40.00
    }

def fita_complementar_response_exemplo_dna() -> dict:
    return {
        "sequenciaId": 1,
        "identificador": "contig_01",
        "paraRna": False,
        "sequenciaOriginal": "ATGAATTCGG",
        "fitaComplementar": "CCGAATTCAT",
        "tamanhoBp": 10,
        "conteudoGcPercent": 40.00
    }

def busca_motivo_response_exemplo() -> dict:
    return {
        "sequenciaId": 1,
        "identificador": "contig_01",
        "motivo": "GAATTC",
        "totalOcorrencias": 1,
        "lstOcorrencias": [
            {"inicio": 3, "fim": 8, "trecho": "GAATTC"}
        ]
    }

def analise_response_exemplo() -> dict:
    return {
        "id": 1,
        "genomaId": 1,
        "genomaCodigoAcesso": "GCA_000149955.2",
        "ferramenta": "RIPper",
        "versaoFerramenta": "1.0",
        "tipoAnalise": "RIP",
        "status": "CONCLUIDA",
        "janelasInvestigadas": 1000,
        "janelasAfetadas": 125,
        "proporcaoAfetadaPercent": 12.500,
        "parametros": {"windowSize": 1000, "slideSize": 500, "minProduct": 1.1},
        "executadoEm": "2026-12-23T-18:00:00Z"
    }

def comparativo_analise_response_exemplo() -> list:
    return [
        {
            "ferramenta": "RIPper",
            "tipoAnalise": "RIP",
            "estiloVida": "PATOGENO",
            "totalAnalises": 2,
            "mediaProporcaoAfetada": 20.0,
            "minProporcaoAfetada": 12.5,
            "maxProporcaoAfetada": 27.5
        }
    ]

def resumo_estatisticas_response_exemplo() -> dict:
    return {
        "totalEspecies": 1,
        "totalGenomas": 2,
        "genomasPorStatus": {"BRUTO": 1, "VALIDADO": 1, "ARQUIVADO": 0},
        "mediaTamanhoGenomaBp": 385000000.0,
        "mediaConteudoGcPercent": 51.25,
        "totalSequencias": 4,
        "totalAnalises": 2
    }

@respx.mock
async def test_listar_genomas_envia_apenas_filtros_informados():
    rota = respx.get(f"{BASE_URL}/api/v1/genomas").mock(
        return_value=httpx.Response(
            OK,
            json={"content": [{"id": 1, "codigoAcesso": "GCA_001"}], "totalElements": 1},
        )
    )

    resultado = await server.listar_genomas(status="VALIDADO", tag="PATOGENO")

    assert rota.called
    assert resultado["totalElements"] == 1
    params = dict(rota.calls.last.request.url.params)
    assert params == {"status": "VALIDADO", "tag": "PATOGENO", "page": "0", "size": "20"}

@respx.mock
async def test_buscar_genoma_404_traduz_problem_detail():
    respx.get(f"{BASE_URL}/api/v1/genomas/999").mock(
        return_value=httpx.Response(
            RESOURCE_NOT_FOUND,
            json={
                "status": 404,
                "title": "Not Found",
                "detail": "Genoma não encontrado: 999",
                "code": "RESOURCE_NOT_FOUND"
            }
        )
    )

    with pytest.raises(GsbApiError) as exc_info:
        await server.buscar_genoma(999)

    assert exc_info.value.status_code == 404
    assert exc_info.value.code == "RESOURCE_NOT_FOUND"
    assert "999" in str(exc_info.value)

@respx.mock
async def test_criar_especie_envia_payload_camel_case():
    rota = respx.post(f"{BASE_URL}/api/v1/especies").mock(
        return_value=httpx.Response(
            CREATED,
            json={"id": 1, "nomeCientifico": "Ascochyta koolunga", "estiloVida": "PATOGENO"}
        )
    )

    resultado = await server.criar_especie(
        nome_cientifico="Ascochyta koolunga", 
        genero="Ascochyta", 
        classe_taxonomica="Dothideomycetes", 
        estilo_vida="PATOGENO", 
        descricao="Fungo fitopatogênico"
    )

    assert rota.called
    assert resultado["id"] == 1
    enviado = json.loads(rota.calls.last.request.content)
    assert enviado["nomeCientifico"] == "Ascochyta koolunga"
    assert enviado["classeTaxonomica"] == "Dothideomycetes"


@respx.mock
async def test_criar_genoma_sucesso():
    rota = respx.post(f"{BASE_URL}/api/v1/genomas").mock(
        return_value=httpx.Response(
            CREATED,
            json=genoma_exemplo()
        )
    )

    exemplo = genoma_exemplo()

    resultado = await server.criar_genoma(
        especie_id=exemplo["especieId"],
        codigo_acesso=exemplo["codigoAcesso"],
        tamanho_bp=exemplo["tamanhoBp"],
        conteudo_gc_percent=exemplo["conteudoGcPercent"],
        n50bp=exemplo["n50bp"],
        quantidade_contigs=exemplo["quantidadeContigs"],
        ano_publicacao=exemplo["anoPublicacao"],
        fonte=exemplo["fonte"]
    )

    assert rota.called
    assert resultado["especieId"] == exemplo["especieId"]
    enviado = json.loads(rota.calls.last.request.content)
    assert enviado["codigoAcesso"] == exemplo["codigoAcesso"]

@respx.mock
async def test_atualizar_status_genoma():

    exemplo = genoma_exemplo()
    genoma_id = exemplo["id"]

    rota = respx.patch(f"{BASE_URL}/api/v1/genomas/{genoma_id}/status").mock(
        return_value=httpx.Response(
            OK,
            json={**exemplo, "status": "VALIDADO"}
        )
    )

    resultado = await server.atualizar_status_genoma(genoma_id, "VALIDADO")

    assert rota.called
    assert resultado["status"] == "VALIDADO"
    enviado = json.loads(rota.calls.last.request.content)
    assert enviado == {"status": "VALIDADO"}

@respx.mock
async def test_obter_fita_complementar_rna():
    
    fita_rna_exemplo = fita_complementar_response_exemplo_rna()
    sequencia_id = fita_rna_exemplo["sequenciaId"]

    rota = respx.get(f"{BASE_URL}/api/v1/sequencias/{sequencia_id}/fita-complementar").mock(
        return_value=httpx.Response(
            OK,
            json=fita_rna_exemplo
        )
    )

    resultado = await server.obter_fita_complementar(sequencia_id, para_rna=True)

    assert rota.called
    params = dict(rota.calls.last.request.url.params)
    assert params == {"paraRna": "true"}
    assert resultado["fitaComplementar"] == fita_rna_exemplo["fitaComplementar"]

@respx.mock
async def test_obter_fita_complementar_dna():

    fita_dna_exemplo = fita_complementar_response_exemplo_dna()
    dna_sequencia_id = fita_dna_exemplo["sequenciaId"]

    rota = respx.get(f"{BASE_URL}/api/v1/sequencias/{dna_sequencia_id}/fita-complementar").mock(
        return_value=httpx.Response(
            OK,
            json=fita_dna_exemplo
        )
    )

    resultado = await server.obter_fita_complementar(dna_sequencia_id, para_rna=False)

    assert rota.called
    params = dict(rota.calls.last.request.url.params)
    assert params == {"paraRna": "false"}
    assert resultado["fitaComplementar"] == fita_dna_exemplo["fitaComplementar"]

@respx.mock
async def test_buscar_motivo_dna():

    exemploResponse = busca_motivo_response_exemplo()
    sequencia_id = exemploResponse["sequenciaId"]

    rota = respx.get(f"{BASE_URL}/api/v1/sequencias/{sequencia_id}/buscar-motivo").mock(
        return_value=httpx.Response(
            OK,
            json=exemploResponse
        )
    )

    resultado = await server.buscar_motivo_dna(sequencia_id, exemploResponse["motivo"])

    assert rota.called
    params = dict(rota.calls.last.request.url.params)
    assert params == {"motivo": exemploResponse["motivo"]}
    assert resultado["totalOcorrencias"] == exemploResponse["totalOcorrencias"]
    assert resultado["lstOcorrencias"][0]["trecho"] == exemploResponse["lstOcorrencias"][0]["trecho"]

@respx.mock
async def test_registrar_analise_com_jsonb():

    exemplo = genoma_exemplo()
    genoma_id = exemplo["id"]

    exemplo_analise = analise_response_exemplo()

    rota = respx.post(f"{BASE_URL}/api/v1/genomas/{genoma_id}/analises").mock(
        return_value=httpx.Response(
            CREATED,
            json=exemplo_analise
        )
    )

    resultado = await server.registrar_analise(genoma_id, 
        ferramenta=exemplo_analise["ferramenta"], 
        tipo_analise=exemplo_analise["tipoAnalise"], 
        versao_ferramenta=exemplo_analise["versaoFerramenta"], 
        status=exemplo_analise["status"], 
        janelas_investigadas=exemplo_analise["janelasInvestigadas"], 
        janelas_afetadas=exemplo_analise["janelasAfetadas"], 
        proporcao_afetada_percent=exemplo_analise["proporcaoAfetadaPercent"], 
        parametros=exemplo_analise["parametros"]
    )

    assert rota.called
    assert resultado["id"] == exemplo_analise["id"]
    assert resultado["parametros"] == exemplo_analise["parametros"]

    enviado = json.loads(rota.calls.last.request.content)
    assert enviado["ferramenta"] == "RIPper"
    assert enviado["proporcaoAfetadaPercent"] == 12.5
    assert enviado["parametros"] == exemplo_analise["parametros"]

@respx.mock
async def test_comparar_analises():

    exemplo_response = comparativo_analise_response_exemplo()

    rota = respx.get(f"{BASE_URL}/api/v1/analises/comparativo").mock(
        return_value=httpx.Response(
            OK,
            json=exemplo_response
        )
    )

    resultado = await server.comparar_analises(
        tipo_analise=exemplo_response[0]["tipoAnalise"], 
        ferramenta=exemplo_response[0]["ferramenta"]
    )

    assert rota.called
    assert resultado[0]["ferramenta"] == exemplo_response[0]["ferramenta"]
    assert resultado[0]["tipoAnalise"] == exemplo_response[0]["tipoAnalise"]

    params = dict(rota.calls.last.request.url.params)
    assert params["ferramenta"] == resultado[0]["ferramenta"]
    assert params["tipoAnalise"] == resultado[0]["tipoAnalise"]


@respx.mock
async def test_resumo_acervo_resource_retorna_json():

    exemplo_resumo = resumo_estatisticas_response_exemplo()

    rota = respx.get(f"{BASE_URL}/api/v1/estatisticas/resumo").mock(
        return_value=httpx.Response(
            OK,
            json=exemplo_resumo
        )
    )

    resultado = await server.obter_resumo_acervo()

    texto = await server.resumo_acervo_resource()

    assert rota.called
    assert resultado["totalEspecies"] == 1
    assert resultado["totalGenomas"] == 2
    assert resultado["genomasPorStatus"] == {"BRUTO": 1, "VALIDADO": 1, "ARQUIVADO": 0}

    assert isinstance(texto, str)
    dados = json.loads(texto)
    assert dados["totalEspecies"] == 1
    assert dados["totalGenomas"] == 2
    assert dados["genomasPorStatus"] == {"BRUTO": 1, "VALIDADO": 1, "ARQUIVADO": 0}

def test_prompt_analisar_perfil_patogenos():
    text = server.analisar_perfil_patogenos("BUSCO")

    assert "BUSCO" in text
    assert "PATOGENO" in text

@respx.mock
async def test_erro_conexao_api_offline():
    rota = respx.get(f"{BASE_URL}/api/v1/estatisticas/resumo").mock(
        side_effect=httpx.ConnectError("Connection refused")
    )

    with pytest.raises(GsbApiError) as exc_info:
        await server.obter_resumo_acervo()

    assert rota.called
    assert exc_info.value.status_code is None
    assert "Não foi possível se conectar" in str(exc_info.value)
    