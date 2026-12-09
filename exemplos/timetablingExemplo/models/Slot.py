from .ModelBase import ModelBase

DIAS_DA_SEMANA = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]

class Slot(ModelBase):
    _filename = "slots"
    def __init__(self, dia="", horario="", **kwargs):
        super().__init__(**kwargs)
        self.dia = dia
        self.horario = horario
    def __str__(self):
        return f"{self.dia} - {self.horario}"
    
    @property
    def dia_index(self):
        try:
            return DIAS_DA_SEMANA.index(self.dia)
        except ValueError:
            return 99

    def __lt__(self, other):
        if self.dia_index == other.dia_index:
            return self.horario < other.horario
        return self.dia_index < other.dia_index

    def delete(self):
        from .SlotTurma import SlotTurma
        from .SlotProfessor import SlotProfessor
        for st in SlotTurma.get_all():
            if st.slot_id == self.id:
                st.delete()
        for sp in SlotProfessor.get_all():
            if sp.slot_id == self.id:
                sp.delete()
        super().delete()
