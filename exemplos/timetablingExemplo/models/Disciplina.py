from .ModelBase import ModelBase

class Disciplina(ModelBase):
    _filename = "disciplinas"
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
                raise Exception(f"O apelido '{self.apelido}' já está em uso por outra disciplina.")
                
        super().save()

    def delete(self):
        from .Alocacao import Alocacao
        for a in Alocacao.get_all():
            if a.disciplina_id == self.id:
                raise Exception(f"A disciplina '{self.nome}' não pode ser excluída pois está associada a uma alocação.")
        super().delete()
