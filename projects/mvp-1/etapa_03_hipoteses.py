from core.hypothesis import Hypothesis

from etapa_02_variaveis import escola, faltas, nota, nota_segundo_periodo, reprovacoes, tempo


h1 = Hypothesis(
    identifier="H1",
    title="Tempo semanal de estudo",
    statement="Faixas de maior tempo de estudo tendem a ter notas finais mais altas.",
    variables=(tempo, nota),
)

h2 = Hypothesis(
    identifier="H2",
    title="Faltas",
    statement="Estudantes com mais faltas tendem a ter notas finais mais baixas.",
    variables=(faltas, nota),
)

h3 = Hypothesis(
    identifier="H3",
    title="Reprovações anteriores",
    statement="Códigos mais altos de reprovações anteriores tendem a acompanhar notas finais mais baixas.",
    variables=(reprovacoes, nota),
)


h4 = Hypothesis(
    identifier="H4",
    title="Desempenho anterior por escola",
    statement="Em ambas as escolas, faixas mais altas de G2 tendem a apresentar notas finais mais altas.",
    variables=(escola, nota_segundo_periodo, nota),
)
