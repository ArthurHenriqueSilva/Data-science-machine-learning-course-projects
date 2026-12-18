# MVP 1 — Student Performance

O primeiro projeto do curso compara a nota final em Português (G3) por faixa de tempo semanal de estudo, número de faltas e histórico de reprovações anteriores no conjunto Student Performance. O estudo também compara a nota final por faixa de desempenho no segundo período, separando as duas escolas.

O notebook, os dados e as hipóteses do MVP ficam nesta pasta. O código reutilizável fica em `framework/`, na raiz do repositório.

## Fonte dos dados

Usamos o arquivo `student-por.csv` da disciplina de Português. O conjunto *Student Performance* foi publicado por Paulo Cortez (2008) no UCI Machine Learning Repository, sob a licença CC BY 4.0. [Página do dataset](https://archive.ics.uci.edu/dataset/320/student+performance) · [DOI](https://doi.org/10.24432/C5TG7T) · [Licença](https://creativecommons.org/licenses/by/4.0/)

## Como executar

A versão de entrega é identificada pela tag mvp-1-entrega, de 17 de dezembro de 2026. [Notebook no Colab](https://colab.research.google.com/github/ArthurHenriqueSilva/Data-science-machine-learning-course-projects/blob/mvp-1-entrega/projects/mvp-1/student_performance.ipynb)

### No Colab

O notebook usa os módulos Python do repositório. Com a versão publicada, use uma célula auxiliar na mesma sessão do notebook. Os comandos obtêm o clone da tag e selecionam sua pasta como diretório de trabalho.

```python
!git clone --branch mvp-1-entrega --single-branch https://github.com/ArthurHenriqueSilva/Data-science-machine-learning-course-projects.git
%cd /content/Data-science-machine-learning-course-projects
```

Abra o notebook da tag e execute as células na ordem, usando o diretório do clone como pasta de trabalho da sessão. Caso o clone já exista, basta executar a linha que seleciona o diretório. Se a sessão for reiniciada, confirme o diretório de trabalho antes de executar o relatório.

### No computador

Instale as dependências do requirements.txt da raiz do clone no ambiente virtual. Abra o Jupyter a partir da raiz do repositório ou de uma subpasta e execute todas as células do notebook. [student_performance.ipynb](student_performance.ipynb)

Quando o CSV estiver disponível localmente, coloque student-por.csv extraído em projects/mvp-1/data/raw/. Se ele estiver ausente, será obtida a cópia oficial da UCI. [ZIP original da UCI](https://archive.ics.uci.edu/ml/machine-learning-databases/00320/student.zip)

O notebook apresenta gráficos de pontos para o tempo de estudo, um gráfico de bolhas para as faltas e histogramas percentuais para as reprovações anteriores e uma comparação de médias por faixa de G2 em cada escola. As tabelas registram as estatísticas descritivas por grupo.

O relatório inclui uma análise complementar de tempo de estudo, faltas e reprovações dentro da mesma escola e do mesmo valor de G2.

## Fluxo da análise de dados

1. **Formulação das hipóteses.** Definir as perguntas e as variáveis de cada comparação.
2. **Aquisição dos dados.** Carregar o CSV local ou obtê-lo da UCI.
3. **Preparação dos dados.** Selecionar colunas, converter tipos, validar os valores e excluir registros sem um par válido.
4. **Transformação** Derivar um código de grupo de cada valor. As faltas passam por discretização em faixas, as reprovações por recodificação binária e o tempo de estudo conserva seus códigos originais.
5. **Agrupamento e agregação.** Reunir as notas pelo código de grupo e calcular frequências e estatísticas descritivas.
6. **Visualização e interpretação.** Apresentar gráficos e tabelas e discutir os padrões e os limites da análise.

A transformação cria os códigos usados para agrupar as observações. A agregação resume as notas de cada grupo. [R for Data Science, capítulo de transformação de dados](https://r4ds.hadley.nz/data-transform)

## Ordem de leitura do código

| Arquivo | Conteúdo |
|---|---|
| [etapa_01_dados.py](etapa_01_dados.py) | Fonte da UCI e caminho para o CSV local. |
| [etapa_02_variaveis.py](etapa_02_variaveis.py) | Definições e regras de validação das colunas. |
| [etapa_03_hipoteses.py](etapa_03_hipoteses.py) | Perguntas do estudo e variáveis de cada comparação. |
| [etapa_04_analise.py](etapa_04_analise.py) | Cálculo das notas médias e outras estatísticas por grupo. |
| [etapa_05_graficos.py](etapa_05_graficos.py) | Gráficos e tabelas do relatório. |
| [etapa_06_investigacoes.py](etapa_06_investigacoes.py) | Configuração das análises e regras curtas para formar os grupos. |

O notebook reúne a metodologia, a execução e a leitura dos resultados.
