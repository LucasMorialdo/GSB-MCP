import json
from typing import Any

from mcp.server.mcpserver import MCPServer

from gsb_mcp.client import GsbClient

mcp = MCPServer(
    "gsb_mcp",
    instructions=(
        "Servidor MCP para consultar e gerenciar dados de bioinformática na API GSB "
        "(espécies, genomas, tags, sequências de DNA, fita complementar, motivos RegEx e análises)."
    ),
)

client = GsbClient()

@mcp.tool()
async def listar_especies(
    classe_taxonomica: str | None = None,
    estilo_vida: str | None = None,
    q: str | None = None,
    page: int = 0,
    size: int = 20
) -> dict[str, Any]:
    """Lista espécies cadastradas na API GSB com paginação e filtros opcionais.

    Args:
        classe_taxonomica: Filtro por classe taxonômica (ex: Dothideomycetes).
        estilo_vida: Valores válidos: PATOGENO, SAPROBIO, ENDOFITICO, SIMBIONTE ou OUTRO.
        q: Busca parcial por nome científico ou gênero.
        page: Página (inicia em 0).
        size: Quantidade de registros por página.
    """
    
    return await client.listar_especies(
        classe_taxonomica=classe_taxonomica,
        estilo_vida=estilo_vida,
        q=q,
        page=page,
        size=size
    )

@mcp.tool()
async def criar_especie(
    nome_cientifico: str,
    genero: str,
    classe_taxonomica: str,
    estilo_vida: str,
    descricao: str | None = None
) -> dict[str, Any]:
    """ Cria espécie na API GSB

    Args:
        nome_cientifico: Nome científico da espécie.
        genero: Gênero a qual a espécie pertence.
        classe_taxonomica: Sua classe taxonômica.
        estilo_vida: Valores válidos: PATOGENO, SAPROBIO, ENDOFITICO, SIMBIONTE ou OUTRO.
        descricao: Descrição adicional, campo opcional.
    """
    return await client.criar_especie(
        nome_cientifico=nome_cientifico,
        genero=genero,
        classe_taxonomica=classe_taxonomica,
        estilo_vida=estilo_vida,
        descricao=descricao
    )

@mcp.tool()
async def listar_genomas(
    especie_id: int | None = None,
    status: str | None = None,
    gc_min: float | None = None,
    gc_max: float | None = None,
    tag: str | None = None,
    q: str | None = None,
    page: int = 0,
    size: int = 20,
) -> dict[str, Any]:
    """Lista genomas cadastrados na API GSB com paginação e filtros adicionais.

    Args:
        especie_id: espécie à qual o genoma está relacionado.
        status: Valores válidos: BRUTO, VALIDADO, ARQUIVADO.
        gc_min: Valor mínimo da quantia de GC presente no genoma.
        gc_max: Valor máximo da quantia de GC presente no genoma.
        tag: Tags relacionadas ao genoma.
        q: Busca parcial por código de acesso ou fonte.
        page: Página (inicia em 0).
        size: Quantidade de registros por página.
    """
    return await client.listar_genomas(
        especie_id=especie_id,
        status=status,
        gc_min=gc_min,
        gc_max=gc_max,
        tag=tag,
        q=q,
        page=page,
        size=size
    )

@mcp.tool()
async def buscar_genoma(
    genoma_id: int
) -> dict[str, Any]:
    """Busca um genoma específico na API GSB.
    
    Args:
        genoma_id: O ID do genoma desejado.
    """
    return await client.buscar_genoma(
        genoma_id=genoma_id
    )

@mcp.tool()
async def atualizar_status_genoma(
    genoma_id: int,
    status: str
) -> dict[str, Any]:
    """Atualiza o STATUS de um genoma na API GSB.

    Args:
        genoma_id: O ID do genoma desejado.
        status: O novo status do genoma. Valores válidos: BRUTO, VALIDADO, ARQUIVADO.
    """
    return await client.atualizar_status_genoma(
        genoma_id=genoma_id,
        status=status
    )

@mcp.tool()
async def adicionar_tag_genoma(
    genoma_id: int,
    nome: str,
    descricao: str | None = None
) -> dict[str, Any]:
    """Adiciona uma TAG ao genoma especificado na API GSB.

    Args:
        genoma_id: O ID do genoma desejado.
        nome: A TAG que será adicionada ao genoma especificado.
        descricao: Descrição da TAG.
    """
    return await client.adicionar_tag_genoma(
        genoma_id=genoma_id,
        nome=nome,
        descricao=descricao
    )

@mcp.tool()
async def listar_sequencias_genoma(
    genoma_id: int,
    page: int = 0,
    size: int = 20
) -> dict[str, Any]:
    """Lista sequências cadastradas a um genoma específico na API GSB.

    Args:
        genoma_id: O ID do genoma desejado.
        page: Página (inicia em 0).
        size: Quantidade de registros por página.
    """
    return await client.listar_sequencias_genoma(
        genoma_id=genoma_id,
        page=page,
        size=size
    )

@mcp.tool()
async def criar_sequencia(
    genoma_id: int,
    identificador: str,
    sequencia_dna: str,
    cabecalho: str | None = None
) -> dict[str, Any]:
    """Cria uma sequência associada a um genoma na API GSB.

    Args:
        genoma_id: O ID do genoma associado.
        identificador: Identificador da sequência que será associada.
        sequencia_dna: Sequência de nucleotídeos podendo ser composta por [ATGCNU].
        cabecalho: Cabeçalho adicional com mais informações além do identificador. Campo opcional.
    """
    return await client.criar_sequencia(
        genoma_id=genoma_id,
        identificador=identificador,
        sequencia_dna=sequencia_dna,
        cabecalho=cabecalho
    )

@mcp.tool()
async def obter_fita_complementar(
    sequencia_id: int,
    para_rna: bool = False
) -> dict[str, Any]:
    """Obtém a fita complementar de uma sequência alvo na API GSB.

    Args:
        sequencia_id: O ID da sequência alvo.
        para_rna: Se True, retorna fita reversa complementar de RNA (pareando A com U em vez de T). Padrão: False (DNA).
    """
    return await client.obter_fita_complementar(
        sequencia_id=sequencia_id,
        para_rna=para_rna
    )

@mcp.tool()
async def buscar_motivo_dna(
    sequencia_id: int,
    motivo: str
) -> dict[str, Any]:
    """Busca um trecho específico (Motivo) em formato 1-Based em uma sequência alvo na API GSB.

    Args:
        sequencia_id: O ID da sequência alvo.
        motivo: O trecho buscado na sequência. RegEx também é aceito.
    """
    return await client.buscar_motivo_dna(
        sequencia_id=sequencia_id,
        motivo=motivo
    )

@mcp.tool()
async def registrar_analise(
    genoma_id: int,
    ferramenta: str,
    tipo_analise: str,
    versao_ferramenta: str | None = None,
    status: str | None = None,
    janelas_investigadas: int | None = None,
    janelas_afetadas: int | None = None,
    proporcao_afetada_percent: float | None = None,
    parametros: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Registra uma análise feita em ferramentas robustas de bioinformática na API GSB.

    Args:
        genoma_id: O ID do genoma a qual a análise está associada.
        ferramenta: Nome da ferramenta utilizada.
        tipo_analise: Tipo de análise feita (BLAST, Shotgun, RIPper, etc).
        versao_ferramenta: Versão da ferramenta utilizada.
        status: Valores válidos: PENDENTE, EM_EXECUCAO, CONCLUIDA, ERRO.
        janelas_investigadas: Quantidade de trechos do genoma investigados.
        janelas_afetadas: Quantidade de trechos do genoma afetados por uma mutação, por exemplo.
        proporcao_afetada_percent: Quando do genoma que foi afetado pela situação analisada, em %.
        parametros: Parâmetros utilizados pela ferramenta.
    """
    return await client.registrar_analise(
        genoma_id=genoma_id,
        ferramenta=ferramenta,
        tipo_analise=tipo_analise,
        versao_ferramenta=versao_ferramenta,
        status=status,
        janelas_investigadas=janelas_investigadas,
        janelas_afetadas=janelas_afetadas,
        proporcao_afetada_percent=proporcao_afetada_percent,
        parametros=parametros
    )

@mcp.tool()
async def comparar_analises(
    tipo_analise: str | None = None,
    ferramenta: str | None = None
) -> list[dict[str, Any]]:
    """Verifica dados das análises feitas pela ferramenta e tipo de análise indicada na API GSB.

    Args:
        tipo_analise: Tipo de análise que foi realizada.
        ferramenta: Ferramenta que foi utilizada para tal análise.
    """
    return await client.comparar_analises(
        tipo_analise=tipo_analise,
        ferramenta=ferramenta
    )

@mcp.tool()
async def obter_resumo_acervo() -> dict[str, Any]:
    """Obtém um resumo de todas os regisros que estão cadastrados na API GSB.
    """
    return await client.obter_resumo_estatisticas()

@mcp.tool()
async def criar_genoma(
    especie_id: int,
    codigo_acesso: str,
    tamanho_bp: int,
    conteudo_gc_percent: float,
    n50bp: int | None = None,
    quantidade_contigs: int | None = None,
    ano_publicacao: int | None = None,
    fonte: str | None = None
) -> dict[str, Any]:
    """Cria um genoma associado a uma espécie na API GSB.

    Args:
        especie_id: ID da espécie a qual esse genoma está associado.
        codigo_acesso: Código de acesso do genoma.
        tamanho_bp: Quantidade de pares de base presentes no genoma.
        conteudo_gc_percent: Proporção de bases nitrogenadas G ou C presentes no genoma.
        n50bp: Tamanho do menor contig que cobre 50% do total do genoma.
        quantidade_contigs: Quantidade de contigs do genoma.
        ano_publicacao: Ano de publicação do sequenciamento do genoma.
        fonte: Fonte da publicação do genoma.
    """
    return await client.criar_genoma(
        especie_id=especie_id,
        codigo_acesso=codigo_acesso,
        tamanho_bp=tamanho_bp,
        conteudo_gc_percent=conteudo_gc_percent,
        n50bp=n50bp,
        quantidade_contigs=quantidade_contigs,
        ano_publicacao=ano_publicacao,
        fonte=fonte
    )

@mcp.tool()
async def listar_analises(
    genoma_id: int | None = None,
    ferramenta: str| None = None,
    tipo_analise: str | None = None,
    status: str | None = None,
    page: int = 0,
    size: int = 20
) -> dict[str, Any]:
    """Lista todas as análises presentes na API GSB com paginação e filtros adicionais.

    Args:
        genoma_id: Filtra por ID do genoma à qual a análise está associada. Campo opcional.
        ferramenta: Filtra por análises utilizando apenas a ferramenta indicada. Campo opcional.
        tipo_analise: Filtra por análises apenas do tipo indicado. Campo opcional.
        status: Filtra apenas por análises com os status indicados. Valores válidos: PENDENTE, EM_EXECUCAO, CONCLUIDA, ERRO. Campo opcional.
        page: Página (inicia em 0).
        size: Quantidade de registros por página (inicia em 20).
    """
    return await client.listar_analises(
        genoma_id=genoma_id,
        ferramenta=ferramenta,
        tipo_analise=tipo_analise,
        status=status,
        page=page,
        size=size
    )

@mcp.resource("gsb://estatisticas/resumo")
async def resumo_acervo_resource() -> str:
    """Retorna o resumo consolidado atual do acervo genômico GSB em JSON"""
    dados = await client.obter_resumo_estatisticas()
    return json.dumps(dados, indent=2, ensure_ascii=False)

@mcp.prompt()
def analisar_perfil_patogenos(ferramenta: str = "RIPper") -> str:
    """Gera um roteiro para comparar análises entre fungos patógenos e outros estilos de vida"""
    return(
        f"Use as ferramentas do GSB para obter o resumo do acervo e o comparativo "
        f"da ferramenta '{ferramenta}'. Compare a proporção média afetada entre espécies "
        f"PATOGENO e demais estilos de vida e destaque os principais achados"
    )

def main() -> None:
    mcp.run()

if __name__ == "__main__":
    main()