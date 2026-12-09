from .ModelBase import ModelBase

class SlotTurma(ModelBase):
    _filename = "slots_turma"
    def __init__(self, turma_id="", slot_id="", **kwargs):
        super().__init__(**kwargs)
        self.turma_id = turma_id
        self.slot_id = slot_id
