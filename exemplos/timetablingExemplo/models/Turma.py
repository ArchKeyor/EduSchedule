from .ModelBase import ModelBase

class Turma(ModelBase):
    _filename = "turmas"
    def __init__(self, nome="", **kwargs):
        super().__init__(**kwargs)
        self.nome = nome

    def delete(self):
        from .Alocacao import Alocacao
        from .SlotTurma import SlotTurma
        for a in Alocacao.get_all():
            if a.turma_id == self.id:
                raise Exception(f"A turma '{self.nome}' não pode ser excluída pois possui alocações.")
        for st in SlotTurma.get_all():
            if st.turma_id == self.id:
                raise Exception(f"A turma '{self.nome}' possui slots associados.")
        super().delete()
