import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(BASE_DIR)
sys.path.append(BASE_DIR)
sys.path.append(PARENT_DIR)
sys.path.append(os.path.join(PARENT_DIR, 'metodosDeSolucao'))

from models.Turma import Turma
from models.Slot import Slot
from models.Disciplina import Disciplina
from models.Professor import Professor
from models.Alocacao import Alocacao
from models.SlotTurma import SlotTurma

# Clean up existing data (bottom-up to respect foreign keys)
from models.SlotProfessor import SlotProfessor

for st in SlotTurma.get_all(): st.delete()
for sp in SlotProfessor.get_all(): sp.delete()
for a in Alocacao.get_all(): a.delete()
for t in Turma.get_all(): t.delete()
for s in Slot.get_all(): s.delete()
for d in Disciplina.get_all(): d.delete()
for p in Professor.get_all(): p.delete()

# 1. Turmas
turmas_nomes = ["Segundo período de EDS", "Quarto período de EDS", "Sexto período de EDS"]
turmas = []
for nome in turmas_nomes:
    t = Turma(nome=nome)
    t.save()
    turmas.append(t)

# 2. Slots (20 slots: 4 per day, Monday to Friday)
dias = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira"]
horarios = ["08:10 - 09:00", "09:00 - 09:50", "10:10 - 11:00", "11:00 - 11:50"]
slots = []
for dia in dias:
    for horario in horarios:
        s = Slot(dia=dia, horario=horario)
        s.save()
        slots.append(s)

# 3. Slots da Turma (todas as turmas têm todos os slots disponíveis)
for t in turmas:
    for s in slots:
        st = SlotTurma(turma_id=t.id, slot_id=s.id)
        st.save()

from models.SlotProfessor import SlotProfessor

for sp in SlotProfessor.get_all(): sp.delete()

# 4. Professores
professores_data = [
    ("João", "Jão"),
    ("Maria", "Maria"),
    ("Iná", "Iná"),
    ("Diana", "Diana"),
    ("Ana", "Ana"),
    ("Sebastião", "Tião"),
    ("Mara", "Mara"),
    ("Carolina", "Carol"),
    ("Lucas", "Lucas"),
    ("Antônio João", "Antônio")
]

professores = []
for i, (nome, apelido) in enumerate(professores_data):
    p = Professor(nome=nome, apelido=apelido)
    p.save()
    professores.append(p)
    
    if i < 3: # 1 dia disp
        dia_disponivel = dias[0]
        for s in slots:
            if s.dia == dia_disponivel:
                SlotProfessor(professor_id=p.id, slot_id=s.id).save()
    elif i < 6: # 2 dias disp
        dias_disponiveis = dias[0:2]
        for s in slots:
            if s.dia in dias_disponiveis:
                SlotProfessor(professor_id=p.id, slot_id=s.id).save()
    else: # Todos os dias
        for s in slots:
            SlotProfessor(professor_id=p.id, slot_id=s.id).save()

# 5. Disciplinas
disciplinas_data = [
    ("Algebra Linear", "Algebra"),
    ("Atividades Práticas MA", "AptaMA"),
    ("Física Experimental", "Física"),
    ("Inglês", "Inglês"),
    ("Linguagem de Programação I", "LPI"),
    ("Probabilidade e Estatística", "PE"),
    ("Aptividades Práticas DH", "AptaDH"),
    ("Complexidade de Algoritmos", "CAED"),
    ("Desebvimento de Software - WEB", "DSWeb"),
    ("Engenharia de Requisitos", "EngReq"),
    ("Gerenciamento de Banco de Dados", "GBD"),
    ("Sistemas Operacionais", "SO"),
    ("Arquitetura de Microservições", "AMSAAS"),
    ("Elaboração de Projeto Final", "EPF"),
    ("Gerenciamento de Projetos", "GenProj"),
    ("Laboratório de Programação e Desenvolvimento", "LabProg"),
    ("Melhores Práticas de Devops", "Devops"),
    ("Teste e Manutenção de Software", "TManut")
]

disciplinas_dict = {}
for nome, apelido in disciplinas_data:
    d = Disciplina(nome=nome, apelido=apelido)
    d.save()
    disciplinas_dict[nome] = d

# 6. Alocações
alocacoes_data = [
    ("Segundo período de EDS", "Algebra Linear", "João", 4, 2, 4),
    ("Segundo período de EDS", "Atividades Práticas MA", "Maria", 4, 2, 4),
    ("Segundo período de EDS", "Física Experimental", "Iná", 4, 2, 4),
    ("Segundo período de EDS", "Inglês", "Diana", 4, 2, 4),
    ("Segundo período de EDS", "Linguagem de Programação I", "Ana", 2, 2, 2),
    ("Segundo período de EDS", "Probabilidade e Estatística", "Sebastião", 2, 2, 2),
    
    ("Quarto período de EDS", "Aptividades Práticas DH", "Mara", 4, 2, 4),
    ("Quarto período de EDS", "Complexidade de Algoritmos", "Carolina", 4, 2, 4),
    ("Quarto período de EDS", "Desebvimento de Software - WEB", "Lucas", 4, 2, 4),
    ("Quarto período de EDS", "Engenharia de Requisitos", "Antônio João", 4, 2, 4),
    ("Quarto período de EDS", "Gerenciamento de Banco de Dados", "João", 2, 2, 2),
    ("Quarto período de EDS", "Sistemas Operacionais", "Maria", 2, 2, 4),
    
    ("Sexto período de EDS", "Arquitetura de Microservições", "Iná", 4, 2, 4),
    ("Sexto período de EDS", "Elaboração de Projeto Final", "Diana", 4, 2, 4),
    ("Sexto período de EDS", "Gerenciamento de Projetos", "Ana", 2, 2, 2),
    ("Sexto período de EDS", "Laboratório de Programação e Desenvolvimento", "Sebastião", 4, 2, 4),
    ("Sexto período de EDS", "Melhores Práticas de Devops", "Mara", 2, 2, 2),
    ("Sexto período de EDS", "Teste e Manutenção de Software", "Carolina", 2, 2, 2),
    ("Sexto período de EDS", "Algebra Linear", "João", 2, 2, 2)
]

turmas_dict = {t.nome: t for t in turmas}
professores_dict = {p.nome: p for p in professores}

for t_nome, d_nome, p_nome, qtd, min_a, max_a in alocacoes_data:
    t_obj = turmas_dict[t_nome]
    d_obj = disciplinas_dict[d_nome]
    p_obj = professores_dict[p_nome]
    
    a = Alocacao(
        turma_id=t_obj.id, 
        disciplina_id=d_obj.id, 
        professor_id=p_obj.id, 
        qtd_aulas=qtd,
        min_aulas_unidas=min_a,
        max_aulas_unidas=max_a
    )
    a.save()

print("Banco de dados populado com sucesso!")
