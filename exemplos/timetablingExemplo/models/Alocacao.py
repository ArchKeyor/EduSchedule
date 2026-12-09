from .ModelBase import ModelBase

class Alocacao(ModelBase):
    _filename = "alocacoes"
    def __init__(self, turma_id="", disciplina_id="", professor_id="", qtd_aulas=1, min_aulas_unidas=1, max_aulas_unidas=4, **kwargs):
        super().__init__(**kwargs)
        self.turma_id = turma_id
        self.disciplina_id = disciplina_id
        self.professor_id = professor_id
        self.qtd_aulas = int(qtd_aulas) if str(qtd_aulas).strip() != "" else 1
        self.min_aulas_unidas = int(min_aulas_unidas) if str(min_aulas_unidas).strip() != "" else 1
        self.max_aulas_unidas = int(max_aulas_unidas) if str(max_aulas_unidas).strip() != "" else 4

    def save(self):
        try:
            self.qtd_aulas = int(self.qtd_aulas)
            self.min_aulas_unidas = int(self.min_aulas_unidas)
            self.max_aulas_unidas = int(self.max_aulas_unidas)
        except ValueError:
            raise Exception("Quantidade de aulas, mínimo e máximo de aulas unidas devem ser números inteiros.")
        if self.qtd_aulas <= 0:
            raise Exception("A quantidade de aulas deve ser maior que zero.")
        if self.min_aulas_unidas <= 0 or self.max_aulas_unidas <= 0 or self.min_aulas_unidas > self.max_aulas_unidas:
            raise Exception("Intervalo inválido para mínimo e máximo de aulas unidas.")
        super().save()
