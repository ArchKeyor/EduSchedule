import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(BASE_DIR)
if PARENT_DIR not in sys.path:
    sys.path.append(PARENT_DIR)
if os.path.join(PARENT_DIR, 'metodosDeSolucao') not in sys.path:
    sys.path.append(os.path.join(PARENT_DIR, 'metodosDeSolucao'))

from timetablingExemplo.ProblemaTimetabling import ProblemaTimetabling
from metodosDeSolucao.HillClimbing import HillClimbing
from metodosDeSolucao.SimulatedAnnealing import SimulatedAnnealing
from metodosDeSolucao.GeneticAlgorithm import GeneticAlgorithm

class SolverManager:
    def __init__(self):
        self.problema = ProblemaTimetabling()

    def resolver_com_hill_climbing(self, iteracoes=1000):
        hc = HillClimbing(maximoDeIteracoes=iteracoes, verbose=False)
        solucao, _ = hc.resolve(self.problema, maximize=False)
        return solucao, self.problema

    def resolver_com_simulated_annealing(self, temperatura_inicial=1000.0, taxa_resfriamento=0.98, iteracoes=2000):
        sa = SimulatedAnnealing(temperaturaInicial=temperatura_inicial, taxaResfriamento=taxa_resfriamento, maximoDeIteracoes=iteracoes)
        solucao, _ = sa.resolve(self.problema, maximize=False)
        return solucao, self.problema
        
    def resolver_com_genetic_algorithm(self, populacao=80, geracoes=200, mutacao=0.3):
        ga = GeneticAlgorithm(tamanhoPopulacao=populacao, geracoes=geracoes, taxaMutacao=mutacao)
        solucao, _ = ga.resolve(self.problema, maximize=False)
        return solucao, self.problema

    # TEste de Commit
