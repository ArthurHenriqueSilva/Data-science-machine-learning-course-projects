from pathlib import Path

from core.dataset import Dataset


dataset = Dataset(
    name="Student Performance — Português",
    description="Registros da disciplina de Português em duas escolas de ensino médio de Portugal.",
    url="https://archive.ics.uci.edu/ml/machine-learning-databases/00320/student.zip",
    local_path=Path(__file__).resolve().parent / "data" / "raw" / "student-por.csv",
)
