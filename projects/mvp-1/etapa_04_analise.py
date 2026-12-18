from collections.abc import Callable
from dataclasses import dataclass
from typing import cast

import pandas as pd

from core.hypothesis import Hypothesis
from core.result import HypothesisResult
from core.variable import Variable


@dataclass(frozen=True)
class ResumoFaixa:
    faixa: str
    notas: pd.Series
    estudantes: int
    media: float
    mediana: float
    variancia: float
    desvio_padrao: float


@dataclass(frozen=True)
class ResultadoDescritivo(HypothesisResult):
    grupos: tuple[ResumoFaixa, ...]
    observacoes: pd.DataFrame


@dataclass(frozen=True)
class ComparacaoDasNotasPorGrupo:
    fator: Variable
    resposta: Variable
    coluna_grupo: str
    rotular_grupo: Callable[[int], str]

    def analyze(self, hypothesis: Hypothesis, data: pd.DataFrame) -> ResultadoDescritivo:
        valores, notas = data.loc[:, [self.fator.name, self.resposta.name]].to_numpy().T
        codigos_grupo = data.loc[:, self.coluna_grupo].to_numpy()
        grupos = []
        for codigo in sorted(set(codigos_grupo.tolist())):
            notas_da_faixa = pd.Series(notas[codigos_grupo == codigo])
            grupos.append(ResumoFaixa(
                faixa=self.rotular_grupo(codigo),
                notas=notas_da_faixa,
                estudantes=len(notas_da_faixa),
                media=float(notas_da_faixa.mean()),
                mediana=float(notas_da_faixa.median()),
                variancia=cast(float, notas_da_faixa.var()),
                desvio_padrao=cast(float, notas_da_faixa.std()),
            ))
        observacoes = pd.DataFrame({"fator": valores, "nota": notas})
        return ResultadoDescritivo(hypothesis.identifier, len(data), tuple(grupos), observacoes)


@dataclass(frozen=True)
class ResultadoPorEscola(HypothesisResult):
    resumo: pd.DataFrame


@dataclass(frozen=True)
class ComparacaoPorEscola:
    coluna_escola: str
    coluna_faixa: str
    coluna_nota: str

    def analyze(self, hypothesis: Hypothesis, data: pd.DataFrame) -> ResultadoPorEscola:
        resumo = (
            data.groupby([self.coluna_escola, self.coluna_faixa], sort=True)[self.coluna_nota]
            .agg(estudantes="size", media="mean", mediana="median")
            .reset_index()
        )
        return ResultadoPorEscola(hypothesis.identifier, len(data), resumo)


@dataclass(frozen=True)
class ResultadoPorEscolaENotaAnterior(HypothesisResult):
    available_sample_size: int
    contrastes: pd.DataFrame


@dataclass(frozen=True)
class ComparacaoPorEscolaENotaAnterior:
    coluna_grupo: str
    referencia: int
    comparacao: int
    minimo_por_grupo: int = 5

    def analyze(self, hypothesis: Hypothesis, data: pd.DataFrame) -> ResultadoPorEscolaENotaAnterior:
        estratos = ["school", "G2"]
        resumos = []
        for codigo, lado in ((self.referencia, "referencia"), (self.comparacao, "comparacao")):
            selecionados = data.loc[data[self.coluna_grupo].eq(codigo)]
            resumo = (
                selecionados.groupby(estratos, sort=True)
                .agg(**{f"n_{lado}": ("G3", "size"), f"media_{lado}": ("G3", "mean")})
                .reset_index()
            )
            resumos.append(resumo)

        contrastes = resumos[0].merge(resumos[1], on=estratos, validate="one_to_one")
        suficientes = contrastes["n_referencia"].ge(self.minimo_por_grupo) & contrastes[
            "n_comparacao"
        ].ge(self.minimo_por_grupo)
        contrastes = contrastes.loc[suficientes].sort_values(estratos).reset_index(drop=True)
        contrastes["diferenca"] = contrastes["media_comparacao"] - contrastes["media_referencia"]
        estudantes_comparados = int(contrastes[["n_referencia", "n_comparacao"]].sum().sum())
        return ResultadoPorEscolaENotaAnterior(
            hypothesis_id=hypothesis.identifier,
            sample_size=estudantes_comparados,
            available_sample_size=len(data),
            contrastes=contrastes,
        )
