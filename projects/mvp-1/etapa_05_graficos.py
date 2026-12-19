from collections.abc import Callable
from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import display

from etapa_02_variaveis import coluna_faixa_g2, rotulos_g2
from etapa_04_analise import ResultadoDescritivo, ResultadoPorEscola


@dataclass(frozen=True)
class ApresentacaoDasNotas:
    grafico: Callable[[ResultadoDescritivo], None]

    def present(self, result: ResultadoDescritivo) -> None:
        if not result.grupos:
            print("Nenhuma observação válida para apresentar.")
            return

        self.grafico(result)
        tabela = pd.DataFrame([
            {
                "Grupo": grupo.faixa,
                "Estudantes": grupo.estudantes,
                "Média": grupo.media,
                "Mediana": grupo.mediana,
                "Variância amostral": grupo.variancia,
                "Desvio padrão": grupo.desvio_padrao,
            }
            for grupo in result.grupos
        ]).set_index("Grupo")
        display(tabela.round(2))


def grafico_tempo_de_estudo(result: ResultadoDescritivo) -> None:
    grupos = result.grupos
    posicoes = np.arange(len(grupos))
    fig, ax = plt.subplots(figsize=(9, 4), layout="constrained")
    ax.scatter(posicoes - 0.08, [g.media for g in grupos], color="#176b73", s=60, label="Média")
    ax.scatter(posicoes + 0.08, [g.mediana for g in grupos], color="#a84917", s=55, marker="D", label="Mediana")
    ax.set_xticks(posicoes, [f"{g.faixa}\n(n={g.estudantes})" for g in grupos])
    ax.set(title="Nota típica por faixa de tempo de estudo", ylabel="Nota final em Português", ylim=(0, 20))
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=0.25)
    ax.legend()
    plt.show()
    plt.close(fig)


def grafico_faltas(result: ResultadoDescritivo) -> None:
    observacoes = result.observacoes
    faltas_observadas = observacoes["fator"].to_numpy()
    notas_observadas = observacoes["nota"].to_numpy()
    limite_individual = 30
    tem_cauda = bool((faltas_observadas > limite_individual).any())
    ultima_coluna = limite_individual + int(tem_cauda)
    faltas_no_grafico = np.minimum(faltas_observadas, ultima_coluna)
    limites_faltas = np.arange(ultima_coluna + 2) - 0.5
    limites_notas = np.arange(22) - 0.5
    frequencias, _, _ = np.histogram2d(
        notas_observadas, faltas_no_grafico, bins=(limites_notas, limites_faltas)
    )
    notas, faltas = frequencias.nonzero()
    contagens = frequencias[notas, faltas]
    maior = int(contagens.max())
    escala = 240 / maior

    fig, ax = plt.subplots(figsize=(10.5, 5.2), layout="constrained")
    estilo = {"color": "#176b73", "alpha": 0.7, "edgecolors": "white", "linewidths": 0.5}
    ax.scatter(faltas, notas, s=contagens * escala, **estilo)

    for referencia in sorted({1, max(1, maior // 2), maior}):
        ax.scatter([], [], s=escala * referencia, label=str(referencia), **estilo)
    ax.legend(title="Estudantes", loc="upper left", bbox_to_anchor=(1.01, 1))

    ax.set(
        title="Faltas e nota final em Português",
        xlabel="Número de faltas",
        ylabel="Nota final em Português",
        xlim=(-0.65, ultima_coluna + 0.65),
        ylim=(-0.65, 20.65),
    )
    ax.set_axisbelow(True)
    ax.grid(color="#dce6ec", linewidth=0.6)
    marcas_x = list(range(0, limite_individual + 1, 5))
    rotulos_x = [str(marca) for marca in marcas_x]
    if tem_cauda:
        marcas_x.append(ultima_coluna)
        rotulos_x.append(f"{limite_individual + 1}+")
    ax.set_xticks(marcas_x, rotulos_x)
    ax.set_yticks(range(0, 21, 5))
    plt.show()
    plt.close(fig)


def grafico_reprovacoes_por_codigo(result: ResultadoDescritivo) -> None:
    grupos = result.grupos
    fig, ax = plt.subplots(figsize=(9, 4), layout="constrained")
    caixas = ax.boxplot(
        [g.notas for g in grupos], widths=0.5, patch_artist=True,
        boxprops={"facecolor": "#c7e6e6", "edgecolor": "#176b73"},
        medianprops={"color": "#154354", "linewidth": 2},
        flierprops={"marker": "o", "markersize": 4, "markeredgecolor": "#176b73"},
    )
    posicoes = range(1, len(grupos) + 1)
    medias = ax.scatter(posicoes, [g.media for g in grupos], color="#a84917", marker="D", zorder=4)
    ax.set_xticks(posicoes, [f"{g.faixa}\n(n={g.estudantes})" for g in grupos])
    ax.set(title="Figura 3A — Nota final por código de reprovações anteriores",
           xlabel="Código original de failures", ylabel="Nota final (G3)", ylim=(-0.6, 20.6))
    ax.set_yticks(range(0, 21, 2))
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=0.25)
    ax.legend([caixas["medians"][0], medias], ["Mediana", "Média"], ncol=2)
    plt.show()
    plt.close(fig)


def grafico_reprovacoes(result: ResultadoDescritivo) -> None:
    grupos = result.grupos
    limites = np.arange(22) - 0.5
    fig, eixos = plt.subplots(1, len(grupos), figsize=(10, 4), sharex=True, sharey=True,
                              squeeze=False, layout="constrained")
    fig.suptitle("Figura 3B — Comparação complementar por presença de reprovação")
    for ax, grupo in zip(eixos[0], grupos, strict=True):
        cor = "#176b73" if grupo.faixa == "Sem registro" else "#a84917"
        pesos = np.full(grupo.estudantes, 100 / grupo.estudantes)
        ax.hist(grupo.notas, bins=limites, weights=pesos, color=cor, edgecolor="white")
        ax.set(title=f"{grupo.faixa} (n={grupo.estudantes})",
               xlabel="Nota final em Português", xlim=(-0.5, 20.5))
        ax.set_xticks(range(0, 21, 5))
        ax.set_axisbelow(True)
        ax.grid(axis="y", alpha=0.25)
    eixos[0, 0].set_ylabel("Estudantes no grupo (%)")
    plt.show()
    plt.close(fig)


class ApresentacaoPorEscola:
    def present(self, result: ResultadoPorEscola) -> None:
        resumo = result.resumo
        if resumo.empty:
            print("Nenhuma observação válida para apresentar.")
            return

        fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
        for escola, grupo in resumo.groupby("school", sort=True):
            ax.plot(grupo[coluna_faixa_g2], grupo["media"], marker="o", label=str(escola))
        ax.set_xticks(range(len(rotulos_g2)), rotulos_g2)
        ax.set(
            title="Nota final média por faixa de G2 e escola",
            xlabel="Nota de Português no segundo período (G2)",
            ylabel="Nota final média (G3)",
            ylim=(0, 20),
        )
        ax.grid(axis="y", alpha=0.25)
        ax.legend(title="Escola")
        plt.show()
        plt.close(fig)

        tabela = resumo.assign(
            faixa_g2=[rotulos_g2[int(codigo)] for codigo in resumo[coluna_faixa_g2].to_numpy()]
        ).rename(columns={
            "school": "Escola",
            coluna_faixa_g2: "Faixa de G2",
            "estudantes": "Estudantes",
            "media": "Média de G3",
            "mediana": "Mediana de G3",
        })
        display(tabela.round(2))


def grafico_diferencas_por_escola_e_g2(tabelas: dict[str, pd.DataFrame]) -> None:
    paineis = (
        ("H1", "Tempo de estudo", "5 a 10 h vs. menos de 2 h · esperado acima de zero"),
        ("H2", "Faltas", "6 ou mais vs. nenhuma · esperado abaixo de zero"),
        ("H3", "Reprovações anteriores", "Com registro vs. sem registro · esperado abaixo de zero"),
    )
    contrastes = pd.concat([tabelas[identificador] for identificador, _, _ in paineis])
    if contrastes.empty:
        print("Nenhum estrato atingiu o mínimo de estudantes para comparação.")
        return

    amplitude = max(1.0, float(np.abs(contrastes["diferenca"].to_numpy()).max()) * 1.18)
    notas_g2 = sorted(int(nota) for nota in contrastes["G2"].unique())
    fig, eixos = plt.subplots(
        3, 1, figsize=(9, 9), sharex=True, sharey=True, layout="constrained"
    )
    fig.suptitle("Diferenças de nota final dentro da mesma escola e nota de G2", fontweight="bold")
    for ax, (identificador, titulo, contraste) in zip(eixos, paineis, strict=True):
        tabela = tabelas[identificador]
        for escola, cor, marcador, deslocamento in (
            ("GP", "#176b73", "o", -0.09), ("MS", "#aa4c1c", "D", 0.09),
        ):
            estratos = tabela.loc[tabela["school"].eq(escola)]
            ax.scatter(
                estratos["G2"].to_numpy() + deslocamento, estratos["diferenca"], label=escola,
                color=cor, marker=marcador, s=48, alpha=0.85,
            )
        ax.axhline(0, color="#334155", linewidth=1, linestyle="--")
        estudantes = int(tabela[["n_referencia", "n_comparacao"]].sum().sum())
        ax.set_title(
            f"{identificador} — {titulo} ({estudantes} estudantes)\n{contraste}",
            loc="left",
            fontsize=11,
        )
        ax.set_ylim(-amplitude, amplitude)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dce6ec", linewidth=0.7)
        ax.spines[["top", "right"]].set_visible(False)
        if tabela.empty:
            ax.text(0.5, 0.55, "Sem grupos comparáveis", transform=ax.transAxes, ha="center")

    eixos[0].legend(title="Escola", loc="upper right", ncols=2)
    eixos[-1].set_xticks(notas_g2)
    eixos[-1].set_xlabel("Nota de Português no segundo período (G2)")
    fig.supylabel("Diferença na média de G3 (pontos)")
    plt.show()
    plt.close(fig)
