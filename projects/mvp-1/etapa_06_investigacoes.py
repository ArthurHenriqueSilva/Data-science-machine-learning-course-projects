from dataclasses import replace

from core.data_transformer import RecodeColumn
from core.investigation import Investigation

from etapa_02_variaveis import (
    coluna_faixa_g2,
    escola,
    faltas,
    nota,
    nota_segundo_periodo,
    reprovacoes,
    tempo,
)
from etapa_03_hipoteses import h1, h2, h3, h4
from etapa_04_analise import (
    ComparacaoDasNotasPorGrupo,
    ComparacaoPorEscolaENotaAnterior,
    ComparacaoPorEscola,
    ResultadoDescritivo,
    ResultadoPorEscolaENotaAnterior,
    ResultadoPorEscola,
)
from etapa_05_graficos import (
    ApresentacaoDasNotas,
    ApresentacaoPorEscola,
    grafico_faltas,
    grafico_reprovacoes,
    grafico_reprovacoes_por_codigo,
    grafico_tempo_de_estudo,
)


def discretizar_faltas(valor: int) -> int:
    if valor == 0:
        return 0
    return 1 if valor <= 5 else 2


coluna_grupo = "codigo_grupo"
rotulos_faltas = ("Nenhuma", "1 a 5", "6 ou mais")
rotulos_reprovacoes = ("Sem registro", "Com registro")


def discretizar_g2(nota: int) -> int:
    if nota < 10:
        return 0
    return 1 if nota < 15 else 2


investigacao_tempo = Investigation[ResultadoDescritivo](
    identifier=h1.identifier,
    description=h1.title,
    analyzer=ComparacaoDasNotasPorGrupo(tempo, nota, tempo.name, tempo.label_for),
    presenters=(ApresentacaoDasNotas(grafico_tempo_de_estudo),),
)

investigacao_faltas = Investigation[ResultadoDescritivo](
    identifier=h2.identifier,
    description=h2.title,
    analyzer=ComparacaoDasNotasPorGrupo(
        faltas, nota, coluna_grupo, rotulos_faltas.__getitem__,
    ),
    presenters=(ApresentacaoDasNotas(grafico_faltas),),
    transformer=RecodeColumn(faltas.name, coluna_grupo, discretizar_faltas),
)

investigacao_reprovacoes = Investigation[ResultadoDescritivo](
    identifier=h3.identifier,
    description=h3.title,
    analyzer=ComparacaoDasNotasPorGrupo(reprovacoes, nota, reprovacoes.name, str),
    presenters=(ApresentacaoDasNotas(grafico_reprovacoes_por_codigo),),
)

investigacao_reprovacoes_binaria = Investigation[ResultadoDescritivo](
    identifier="H3-binaria",
    description="Presença de reprovação anterior",
    analyzer=ComparacaoDasNotasPorGrupo(
        reprovacoes, nota, coluna_grupo, rotulos_reprovacoes.__getitem__,
    ),
    presenters=(ApresentacaoDasNotas(grafico_reprovacoes),),
    transformer=RecodeColumn(reprovacoes.name, coluna_grupo, lambda valor: int(valor > 0)),
)


investigacao_desempenho_anterior = Investigation[ResultadoPorEscola](
    identifier=h4.identifier,
    description=h4.title,
    analyzer=ComparacaoPorEscola(escola.name, coluna_faixa_g2, nota.name),
    presenters=(ApresentacaoPorEscola(),),
    transformer=RecodeColumn(nota_segundo_periodo.name, coluna_faixa_g2, discretizar_g2),
)


# Contrastes dentro da mesma escola e da mesma nota de segundo período.
configuracoes_estratificadas = (
    (h1, tempo.name, 1, 3, "5 a 10 h vs. menos de 2 h", None),
    (h2, coluna_grupo, 0, 2, "6 ou mais faltas vs. nenhuma",
     RecodeColumn(faltas.name, coluna_grupo, discretizar_faltas)),
    (h3, coluna_grupo, 0, 1, "Com reprovação anterior vs. sem registro",
     RecodeColumn(reprovacoes.name, coluna_grupo, lambda valor: int(valor > 0))),
)

investigacoes_estratificadas = tuple(
    (
        replace(hipotese, variables=(*hipotese.variables, escola, nota_segundo_periodo)),
        Investigation[ResultadoPorEscolaENotaAnterior](
            identifier=f"{hipotese.identifier}-estratos",
            description=descricao,
            analyzer=ComparacaoPorEscolaENotaAnterior(coluna, referencia, comparacao),
            transformer=transformer,
        ),
    )
    for hipotese, coluna, referencia, comparacao, descricao, transformer in configuracoes_estratificadas
)
