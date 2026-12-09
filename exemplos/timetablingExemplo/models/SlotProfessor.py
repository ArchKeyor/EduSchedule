from .ModelBase import ModelBase

class SlotProfessor(ModelBase):
    _filename = "slots_professores"
    def __init__(self, professor_id="", slot_id="", **kwargs):
        super().__init__(**kwargs)
        self.professor_id = professor_id
        self.slot_id = slot_id
