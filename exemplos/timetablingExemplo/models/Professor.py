from .ModelBase import ModelBase

class Professor(ModelBase):
    _filename = "professores"
    def __init__(self, nome="", apelido="", **kwargs):
        super().__init__(**kwargs)
        self.nome = nome
        self.apelido = apelido

    def save(self):
        if len(self.apelido) > 8:
            raise Exception("O apelido não pode ter mais de 8 caracteres.")
        
        # Check uniqueness
        items = self.get_all()
        for item in items:
            if item.apelido == self.apelido and item.id != self.id:
                raise Exception(f"O apelido '{self.apelido}' já está em uso por outro professor.")
                
        super().save()

    def delete(self):
        from .Alocacao import Alocacao
        from .SlotProfessor import SlotProfessor
        for a in Alocacao.get_all():
            if a.professor_id == self.id:
                raise Exception(f"O professor '{self.nome}' não pode ser excluído pois possui alocações.")
        for sp in SlotProfessor.get_all():
            if sp.professor_id == self.id:
                raise Exception(f"O professor '{self.nome}' possui disponibilidade de slots associada.")
        super().delete()
