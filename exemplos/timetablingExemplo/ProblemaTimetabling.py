import sys
import os
import random
import copy
# Teste de Commit
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARENT_DIR = BASE_DIR
sys.path.append(BASE_DIR)
sys.path.append(os.path.join(PARENT_DIR, 'metodosDeSolucao'))
from metodosDeSolucao.Problema import Problema
from timetablingExemplo.models.Professor import Professor
from timetablingExemplo.models.Turma import Turma
from timetablingExemplo.models.Slot import Slot
from timetablingExemplo.models.Disciplina import Disciplina
from timetablingExemplo.models.Alocacao import Alocacao
from timetablingExemplo.models.SlotTurma import SlotTurma
from timetablingExemplo.models.SlotProfessor import SlotProfessor

class ProblemaTimetabling(Problema):
    def __init__(self):
        self.professores = Professor.get_all()
        self.turmas = Turma.get_all()
        self.slots = sorted(Slot.get_all())
        self.disciplinas = Disciplina.get_all()
        self.alocacoes = Alocacao.get_all()
        self.slots_turma = SlotTurma.get_all()
        self.slots_professor = SlotProfessor.get_all()
        
        self.prof_map = {p.id: p for p in self.professores}
        self.turma_map = {t.id: t for t in self.turmas}
        self.slot_map = {s.id: s for s in self.slots}
        self.disc_map = {d.id: d for d in self.disciplinas}
        
        # Mapeamento de slots da turma (para facilitar acesso)
        self.turma_slots_validos = {}
        for st in self.slots_turma:
            if st.slot_id in self.slot_map:
                if st.turma_id not in self.turma_slots_validos:
                    self.turma_slots_validos[st.turma_id] = []
                if st.slot_id not in self.turma_slots_validos[st.turma_id]:
                    self.turma_slots_validos[st.turma_id].append(st.slot_id)
            
        self.prof_slots_validos = {}
        for sp in self.slots_professor:
            if sp.slot_id in self.slot_map:
                if sp.professor_id not in self.prof_slots_validos:
                    self.prof_slots_validos[sp.professor_id] = []
                if sp.slot_id not in self.prof_slots_validos[sp.professor_id]:
                    self.prof_slots_validos[sp.professor_id].append(sp.slot_id)
            
        # Lista de demandas que precisam ser alocadas
        self.demandas = []
        for alocacao in self.alocacoes:
            for _ in range(int(alocacao.qtd_aulas)):
                self.demandas.append(alocacao)
                
    def avalia_com_detalhes(self, solucao):
        """
        solucao é um dicionário onde a chave é (turma_id, slot_id) e o valor é um objeto Alocacao ou None
        Retorna (fitness, detalhes). Menor fitness é melhor (0 é o ideal para restrições fortes).
        Como é um problema de minimização de penalidades:
        Restrições fortes = peso alto (1000)
        Restrições fracas = peso baixo (100)
        """
        penalidade = 0
        detalhes = []
        violacoes_slots = {}
        
        # Helper para marcar violações sem sobrescrever Forte com Fraca
        def marcar_violacao(t_id, s_id, nivel):
            atual = violacoes_slots.get((t_id, s_id))
            if atual != "Forte": # Forte sempre tem prioridade
                violacoes_slots[(t_id, s_id)] = nivel
                
        # 1. Professores não podem ser alocados no mesmo slot em duas turmas diferentes (Restrição Forte)
        slot_professor = {} # slot_id -> lista de (turma_id, prof_id)
        for (turma_id, slot_id), alocacao in solucao.items():
            if alocacao:
                prof = alocacao.professor_id
                prof_nome = self.prof_map[prof].apelido if prof in self.prof_map else prof
                slot_str = str(self.slot_map[slot_id]) if slot_id in self.slot_map else slot_id
                if slot_id not in slot_professor:
                    slot_professor[slot_id] = []
                for t_id_existente, p_existente in slot_professor[slot_id]:
                    if p_existente == prof:
                        penalidade += 1000
                        detalhes.append(f"Forte: Professor {prof_nome} alocado duas vezes no slot {slot_str}")
                        marcar_violacao(turma_id, slot_id, "Forte")
                        marcar_violacao(t_id_existente, slot_id, "Forte")
                slot_professor[slot_id].append((turma_id, prof))
                
                # Checar disponibilidade do professor
                if prof in self.prof_slots_validos:
                    if slot_id not in self.prof_slots_validos[prof]:
                        penalidade += 1000
                        detalhes.append(f"Forte: Professor {prof_nome} não tem disponibilidade no slot {slot_str}")
                        marcar_violacao(turma_id, slot_id, "Forte")
                
                # Checar se a alocação pertence à turma correta
                if alocacao.turma_id != turma_id:
                    penalidade += 1000
                    t_nome = self.turma_map[turma_id].nome if turma_id in self.turma_map else turma_id
                    detalhes.append(f"Forte: Alocação em turma incorreta ({t_nome})")
                    marcar_violacao(turma_id, slot_id, "Forte")
        
        # 2. Todas as aulas (demandas) devem ser alocadas na quantidade exata (Restrição Forte)
        contagem_alocacoes = {}
        for alocacao in solucao.values():
            if alocacao is not None:
                contagem_alocacoes[alocacao.id] = contagem_alocacoes.get(alocacao.id, 0) + 1
        for aloc in self.alocacoes:
            qtd_esperada = int(aloc.qtd_aulas)
            qtd_atual = contagem_alocacoes.get(aloc.id, 0)
            if qtd_atual < qtd_esperada:
                faltam = qtd_esperada - qtd_atual
                penalidade += faltam * 1000
                d_nome = self.disc_map[aloc.disciplina_id].apelido if aloc.disciplina_id in self.disc_map else aloc.disciplina_id
                t_nome = self.turma_map[aloc.turma_id].nome if aloc.turma_id in self.turma_map else aloc.turma_id
                detalhes.append(f"Forte: Faltam {faltam} aulas de {d_nome} na turma {t_nome}")
            elif qtd_atual > qtd_esperada:
                excesso = qtd_atual - qtd_esperada
                penalidade += excesso * 1000
                d_nome = self.disc_map[aloc.disciplina_id].apelido if aloc.disciplina_id in self.disc_map else aloc.disciplina_id
                t_nome = self.turma_map[aloc.turma_id].nome if aloc.turma_id in self.turma_map else aloc.turma_id
                detalhes.append(f"Forte: Excesso de {excesso} aulas de {d_nome} na turma {t_nome}")
            
        # 3. Turmas com janelas no horário (Restrição Fraca)
        # 4. Professores com janelas no horário (Restrição Fraca)
        # Avaliar as janelas requer saber a ordem dos slots. Assumiremos que a ordem da lista self.slots reflete a ordem cronológica
        
        # Agrupar slots por turma
        turma_slots_ocupados = {}
        for (turma_id, slot_id), alocacao in solucao.items():
            if alocacao:
                if turma_id not in turma_slots_ocupados:
                    turma_slots_ocupados[turma_id] = []
                turma_slots_ocupados[turma_id].append(slot_id)
                
        # Calcular janelas para turmas
        slot_indices = {s.id: i for i, s in enumerate(self.slots)}
        for turma_id, slots in turma_slots_ocupados.items():
            indices = sorted([slot_indices.get(s, -1) for s in slots if s in slot_indices])
            indices = [i for i in indices if i != -1]
            if len(indices) > 1:
                janelas = 0
                for i in range(1, len(indices)):
                    if indices[i] - indices[i-1] > 1:
                        # Verificar se estão no mesmo dia
                        slot_atual = self.slots[indices[i]]
                        slot_prev = self.slots[indices[i-1]]
                        if slot_atual.dia == slot_prev.dia:
                            vazios = indices[i] - indices[i-1] - 1
                            janelas += vazios
                            # Marcar todos os slots ocupados envolvidos (ou só os vazios? As restrições caem sobre os slots alocados em torno da janela)
                            marcar_violacao(turma_id, slot_atual.id, "Fraca")
                            marcar_violacao(turma_id, slot_prev.id, "Fraca")
                if janelas > 0:
                    penalidade += janelas * 100
                    t_nome = self.turma_map[turma_id].nome if turma_id in self.turma_map else turma_id
                    detalhes.append(f"Fraca: Turma {t_nome} possui {janelas} slots de janela")

        # Janelas para professores
        prof_slots_ocupados = {}
        for (turma_id, slot_id), alocacao in solucao.items():
            if alocacao:
                prof = alocacao.professor_id
                if prof not in prof_slots_ocupados:
                    prof_slots_ocupados[prof] = []
                prof_slots_ocupados[prof].append(slot_id)

        for prof_id, slots in prof_slots_ocupados.items():
            indices = sorted([slot_indices.get(s, -1) for s in slots if s in slot_indices])
            indices = [i for i in indices if i != -1]
            if len(indices) > 1:
                janelas = 0
                for i in range(1, len(indices)):
                    if indices[i] - indices[i-1] > 1:
                        slot_atual = self.slots[indices[i]]
                        slot_prev = self.slots[indices[i-1]]
                        if slot_atual.dia == slot_prev.dia:
                            vazios = indices[i] - indices[i-1] - 1
                            janelas += vazios
                            
                            # Para janelas do professor, precisamos achar as turmas associadas a esses slots para ele
                            for (t_id, s_id), alocacao in solucao.items():
                                if alocacao and alocacao.professor_id == prof_id:
                                    if s_id in (slot_atual.id, slot_prev.id):
                                        marcar_violacao(t_id, s_id, "Fraca")
                if janelas > 0:
                    penalidade += janelas * 100
                    prof_nome = self.prof_map[prof_id].apelido if prof_id in self.prof_map else prof_id
                    detalhes.append(f"Fraca: Professor {prof_nome} possui {janelas} slots de janela")
                    
        # Continuidade de disciplinas
        disciplinas_dict = {d.id: d for d in self.disciplinas}
        turma_dia_slots = {}
        for (t_id, s_id), aloc in solucao.items():
            if aloc:
                s_obj = next((s for s in self.slots if s.id == s_id), None)
                if s_obj:
                    key = (t_id, s_obj.dia)
                    if key not in turma_dia_slots:
                        turma_dia_slots[key] = []
                    turma_dia_slots[key].append((s_obj, aloc))
        
        for (t_id, dia), slots_aloc in turma_dia_slots.items():
            slots_aloc = sorted(slots_aloc, key=lambda x: slot_indices.get(x[0].id, -1))
            if not slots_aloc: continue
            
            blocos = []
            atual_aloc = slots_aloc[0][1]
            atual_disc = atual_aloc.disciplina_id
            tamanho = 1
            bloco_slots = [slots_aloc[0][0].id]
            for i in range(1, len(slots_aloc)):
                s, aloc = slots_aloc[i]
                s_prev, aloc_prev = slots_aloc[i-1]
                
                idx_atual = slot_indices.get(s.id, -1)
                idx_prev = slot_indices.get(s_prev.id, -1)
                
                if aloc.disciplina_id == atual_disc and idx_atual == idx_prev + 1:
                    tamanho += 1
                    bloco_slots.append(s.id)
                else:
                    blocos.append((atual_aloc, tamanho, bloco_slots))
                    atual_aloc = aloc
                    atual_disc = aloc.disciplina_id
                    tamanho = 1
                    bloco_slots = [s.id]
            blocos.append((atual_aloc, tamanho, bloco_slots))
            
            for aloc, tamanho, slots_do_bloco in blocos:
                d_obj = disciplinas_dict.get(aloc.disciplina_id)
                if d_obj:
                    min_a = getattr(aloc, 'min_aulas_unidas', 1)
                    max_a = getattr(aloc, 'max_aulas_unidas', 4)
                    
                    if min_a is None or str(min_a).strip() == '': min_a = 1
                    if max_a is None or str(max_a).strip() == '': max_a = 4
                    min_a = int(min_a)
                    max_a = int(max_a)
                    
                    if tamanho < min_a:
                        pen = (min_a - tamanho) * 100
                        penalidade += pen
                        detalhes.append(f"Fraca: Disciplina {d_obj.apelido} possui bloco de {tamanho} aulas (min {min_a}) no dia {dia}")
                        for sid in slots_do_bloco: marcar_violacao(t_id, sid, "Fraca")
                    if tamanho > max_a:
                        pen = (tamanho - max_a) * 100
                        penalidade += pen
                        detalhes.append(f"Fraca: Disciplina {d_obj.apelido} possui bloco de {tamanho} aulas (max {max_a}) no dia {dia}")
                        for sid in slots_do_bloco: marcar_violacao(t_id, sid, "Fraca")
                        
        return penalidade, detalhes, violacoes_slots

    def avalia(self, solucao):
        penalidade, _, _ = self.avalia_com_detalhes(solucao)
        return float(penalidade)

    def geraSolucaoAleatoria(self):
        """
        Retorna uma solução. O formato da solução é um dicionário: {(turma_id, slot_id): alocacao}
        """
        solucao = {}
        demandas_pendentes = list(self.demandas)
        random.shuffle(demandas_pendentes)
        
        # Preparar espaços válidos
        espacos_disponiveis = []
        for turma_id, slots in self.turma_slots_validos.items():
            for slot_id in slots:
                espacos_disponiveis.append((turma_id, slot_id))
                solucao[(turma_id, slot_id)] = None
                
        random.shuffle(espacos_disponiveis)
        
        # Alocar as demandas nos espaços disponíveis que coincidam com a turma da demanda
        for demanda in demandas_pendentes:
            alocado = False
            for i, (t_id, s_id) in enumerate(espacos_disponiveis):
                if t_id == demanda.turma_id and solucao[(t_id, s_id)] is None:
                    solucao[(t_id, s_id)] = demanda
                    alocado = True
                    break
                    
        return solucao

    def geraVizinhos(self, solucao):
        """
        Gera vizinhos trocando duas aulas de lugar dentro da mesma turma ou movendo uma aula para um slot vazio
        """
        vizinhos = []
        chaves_por_turma = {}
        for t_id, s_id in solucao.keys():
            if t_id not in chaves_por_turma:
                chaves_por_turma[t_id] = []
            chaves_por_turma[t_id].append((t_id, s_id))

        turmas_validas = [t_id for t_id, chs in chaves_por_turma.items() if len(chs) >= 2]
        if not turmas_validas:
            return vizinhos

        for _ in range(30):
            t_id = random.choice(turmas_validas)
            chs = chaves_por_turma[t_id]
            c1, c2 = random.sample(chs, 2)
            a1, a2 = solucao[c1], solucao[c2]
            if a1 is not a2 and (a1 is None or a2 is None or a1.id != a2.id):
                vizinho = copy.copy(solucao)
                vizinho[c1], vizinho[c2] = vizinho[c2], vizinho[c1]
                vizinhos.append(vizinho)

        if not vizinhos:
            vizinhos.append(copy.copy(solucao))

        return vizinhos
