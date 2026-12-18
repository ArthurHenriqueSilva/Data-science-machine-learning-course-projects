from core.column_rule import whole_numbers
from core.variable import Variable, VariableType


tempo = Variable(
    name="studytime",
    description="Tempo semanal de estudo",
    statistical_type=VariableType.ORDINAL,
    dtype="int64",
    allowed_values=(1, 2, 3, 4),
    categories=((1, "Menos de 2 h"), (2, "2 a 5 h"), (3, "5 a 10 h"), (4, "Mais de 10 h")),
)

nota = Variable(
    name="G3",
    description="Nota final em Português",
    statistical_type=VariableType.DISCRETE,
    dtype="int64",
    minimum=0,
    maximum=20,
    rules=(whole_numbers,),
)

faltas = Variable(
    name="absences",
    description="Número de faltas",
    statistical_type=VariableType.DISCRETE,
    dtype="int64",
    minimum=0,
    rules=(whole_numbers,),
)

reprovacoes = Variable(
    name="failures",
    description="Histórico de reprovações anteriores",
    statistical_type=VariableType.ORDINAL,
    dtype="int64",
    allowed_values=(0, 1, 2, 3, 4),
)


nota_segundo_periodo = Variable(
    name="G2",
    description="Nota de Português no segundo período",
    statistical_type=VariableType.DISCRETE,
    dtype="int64",
    minimum=0,
    maximum=20,
    rules=(whole_numbers,),
)
escola = Variable(
    name="school",
    description="Escola frequentada pelo estudante",
    statistical_type=VariableType.NOMINAL,
    dtype="string",
    allowed_values=("GP", "MS"),
)


coluna_faixa_g2 = "faixa_g2"
rotulos_g2 = ("0 a 9", "10 a 14", "15 a 20")
