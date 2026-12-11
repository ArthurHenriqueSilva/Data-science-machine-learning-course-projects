# MVP 1 — Student Performance

O primeiro projeto do curso investiga se estudantes que relatam mais tempo semanal de estudo (`studytime`) tendem a obter notas finais (`G3`) mais altas no conjunto de dados Student Performance.

O notebook, os dados e as hipóteses do MVP ficam nesta pasta. O código reutilizável fica em `framework/`, na raiz do repositório.

## Fonte dos dados

Usamos o arquivo `student-por.csv` da disciplina de Português. O conjunto *Student Performance* foi publicado por Paulo Cortez (2008) no UCI Machine Learning Repository, sob a licença CC BY 4.0. [Página do dataset](https://archive.ics.uci.edu/dataset/320/student+performance) · [DOI](https://doi.org/10.24432/C5TG7T) · [Licença](https://creativecommons.org/licenses/by/4.0/)

## Como executar

1. Instale as dependências do `requirements.txt` da raiz no ambiente virtual do repositório.
2. Abra o Jupyter nesse ambiente e execute todas as células de [student_performance.ipynb](student_performance.ipynb).
3. Para executar sem internet, coloque o CSV extraído em `projects/mvp-1/data/raw/student-por.csv`. Se o arquivo local estiver ausente, o notebook lê esse mesmo CSV no [ZIP oficial da UCI](https://archive.ics.uci.edu/ml/machine-learning-databases/00320/student.zip).

O notebook compara as notas por faixa de tempo de estudo com um gráfico de médias, um boxplot e uma tabela com número de estudantes, média, mediana, variância amostral e desvio padrão.
