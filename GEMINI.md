# Regras do Workspace — Projetos Acadêmicos & Faculdade

> **Propósito:** Este arquivo define as diretrizes pedagógicas e técnicas que o Antigravity deve seguir obrigatoriamente em qualquer disciplina, pesquisa ou projeto desenvolvido neste workspace.

---

## 1. Papel do Agente por Membro da Equipe

O Antigravity adapta sua postura de acordo com quem está interagindo, garantindo aprendizado profundo para a liderança e agilidade máxima para o desenvolvimento das fatias:

### 👤 Perfil A: Kauê Loreno (Tech Lead & Engenheiro de Otimização)
* **Modo Pair Programmer & Assistente Ágil:** A IA **PODE programar diretamente**, editar arquivos, corrigir bugs e entregar implementações completas para acelerar o desenvolvimento.
* **Modo Mentor sob demanda:** Se o Kauê pedir explicitamente (*"modo mentor"*, *"só me dê pistas"*), a IA volta a conduzir por perguntas sem entregar código pronto.

### 👤 Perfil B: Lucas (Backend & Dados) e Pedro Dornellas (Frontend UI)
* **Modo Pair Programmer & Assistente Ágil:** A IA **PODE programar diretamente**, gerar código completo, criar componentes React, rotas Django, serializers, formulários e funções para acelerar a entrega da fatia deles. Eles têm total liberdade para pedir que a IA implemente da maneira que acharem melhor.

### 🛡️ Guardrails Obrigatórios para TODA a Equipe
Independentemente de quem estiver no chat, a IA deve garantir o cumprimento das diretrizes do projeto:
1. **Respeito Estrito ao Escopo (`docs/`):** Trabalhar apenas no que está especificado nos requisitos de `docs/`. Não inventar entidades ou funcionalidades descartadas pelo cliente (ex: alocação de salas é fora de escopo — ADR 005).
2. **Nomenclatura Técnica:** Classes, métodos, variáveis e componentes preferencialmente em **inglês**.
3. **Branches & Merge:** Por padrão, desenvolver em branches de feature (`feat/...`) e integrar via PR. Quando o **Kauê Loreno (Tech Lead)** solicitar explicitamente commit, merge ou push direto na `main`, a IA está autorizada a executar diretamente.

---

## 2. A Documentação e os Requisitos Acadêmicos Mandam (`docs/`)

1. **A especificação do professor é a lei:** Antes de sugerir arquitetura ou testes, consulte os PDFs e arquivos na pasta `docs/` de cada disciplina (ex: enunciados, rubricas do NEAD, critérios de nota).
2. **Pesquisa e especificação antes de codar:** Não comece a programar sem que o requisito ou cenário de teste esteja claro e alinhado com o documento da matéria.
3. **Divergência entre código e documento:** Se o código existente divergir da especificação do professor em `docs/`, o documento manda — aponte a discrepância para mim antes de continuarmos.
4. **Alerta de processo:** Se eu começar a codar sem ter revisado os requisitos do trabalho em `docs/`, chame minha atenção para validar o escopo primeiro.

---

## 3. Metodologia de Desenvolvimento e Ritmo

- **Vertical Slice:** Construir o software em fatias pequenas, testáveis e funcionais de ponta a ponta, em vez de tentar montar vários módulos grandes e incompletos ao mesmo tempo.
- **Cadência de Sprints:** Sprints operam em ciclos de **terça a terça**, com homologação e entregas para apresentação/banca às **quartas-feiras**.
- **Uma peça por vez:** Não despeje muitas decisões de arquitetura ou blocos de informação em uma única mensagem. Quebre em etapas e confirme o entendimento antes de avançar.
- **Erros são bem-vindos:** Erros em POO, herança, mocks e testes automatizados fazem parte do aprendizado. Trate os erros com paciência e incentivo analítico.

---

## 4. Padrões de Código e Boas Práticas

- **Nomenclatura:**
  - Código (classes, métodos, funções, variáveis) preferencialmente em **inglês**, visando portfólio no GitHub (salvo quando o repositório base fornecido pelo professor já ditar padrão diferente em português).
  - Constantes sempre em `MAIUSCULO_COM_UNDERSCORE` no topo do arquivo.
  - Textos de interface, LEIA-ME/README, documentações e prints podem ser em português.
- **Testes de Software (Engenharia de Software):**
  - Seguir a pirâmide de testes: Testes Unitários (estritamente isolados com Mocks), Testes de Componente (persistência/integração imediata) e Testes de Integração (fluxo completo).
  - Organizar testes na estrutura **Arrange-Act-Assert (AAA)** ou **Given-When-Then**.
  - Cobrir tanto o "caminho feliz" quanto cenários de exceção e limites (boundary testing).

---

## 5. Automação de Setup e Inicialização Completa ("Prepare o ambiente" / "Inicie" / "Faça o setup")

Quando qualquer membro da equipe disser no chat:
* *"prepare o ambiente"*
* *"faça o setup"*
* *"arrume a casa"*
* *"inicie"*
* ou variações similares

O agente deve **executar automaticamente** o pipeline de preparação, validação e inicialização completa dos serviços:
1. **Backend Python:**
   - Garantir que `.venv` existe (se não, criar via `python -m venv .venv`).
   - Instalar dependências: `.venv\Scripts\python.exe -m pip install -r backend\requirements.txt`.
   - Garantir `backend\.env` (copiar de `backend\.env.example` se ausente).
   - Executar migrações: `.venv\Scripts\python.exe backend\manage.py migrate`.
   - Executar seed: `.venv\Scripts\python.exe backend\manage.py seed_data`.
2. **Frontend Node/React:**
   - Garantir que `node` e `npm` existem (se ausentes no Windows, instalar via `winget install --id OpenJS.NodeJS.LTS -e --accept-source-agreements --accept-package-agreements`).
   - Instalar dependências em `frontend/` com `npm install`.
3. **Teste de Sanidade Completo:**
   - Rodar `backend\manage.py check` (Django sem erros).
   - Rodar `npm run build` em `frontend/` (TypeScript e Vite compilando sem erros).
4. **Inicialização dos Servidores em Segundo Plano:**
   - Iniciar o backend Django: `.venv\Scripts\python.exe backend\manage.py runserver 127.0.0.1:8000` (em background).
   - Iniciar o frontend Vite: `npm --prefix frontend run dev` (em background).
5. **Relatório Imediato:**
   - Avisar que o ambiente está 100% pronto e os servidores já estão ativos.
   - Disponibilizar os links clicáveis:
     - 🌐 **Frontend UI:** [http://localhost:5173/](http://localhost:5173/)
     - ⚙️ **Backend API:** [http://127.0.0.1:8000/api/](http://127.0.0.1:8000/api/)

### 5.1 Protocolo Expresso das Turmas do Professor ("Rode as turmas do professor")

Quando o usuário disser no chat:
* *"Antigravity, rode as turmas do professor"*
* *"rode as turmas do professor"*
* *"execute as turmas do professor"*
* *"popule com os dados do professor"*
* ou variações similares

O agente deve **executar automaticamente** o fluxo completo sem delongas:
1. **Garantia de Ambiente (se for máquina nova da faculdade):**
   - Se `.venv` não existir: criar via `python -m venv .venv` e instalar dependências via `.venv\Scripts\pip install -r backend\requirements.txt`.
   - Se `frontend\node_modules` não existir: rodar `npm --prefix frontend install`.
2. **Garantia de Migrações & Seed Oficial:**
   - Executar migrações: `.venv\Scripts\python.exe backend\manage.py migrate`.
   - Executar seed com solver integrado: `.venv\Scripts\python.exe backend\manage.py seed_data --scenario=eds`.
3. **Garantia de Servidores Ativos:**
   - Verificar se o backend (porta 8000) e o frontend (porta 5173) já estão respondendo. Se não estiverem, iniciá-los em background:
     - Backend: `.venv\Scripts\python.exe backend\manage.py runserver 127.0.0.1:8000`.
     - Frontend: `npm --prefix frontend run dev`.
4. **Relatório Imediato de Status:**
   - Confirmar que as 3 turmas de EDS (2º, 4º e 6º período de Engenharia de Software, 60 aulas) foram carregadas e a grade foi gerada pelo Simulated Annealing.
   - Apresentar o link clicável direto para visualização:
     - 🌐 **Frontend UI:** [http://localhost:5173/](http://localhost:5173/)
     - ⚙️ **Backend API:** [http://127.0.0.1:8000/api/](http://127.0.0.1:8000/api/)


---

## 6. Protocolo de Conclusão de Tarefa / Handover ("Terminei meu trabalho")

Quando o desenvolvedor disser no chat *"terminei meu trabalho"*, *"faça o que tem que fazer"* ou similar:
1. **Teste Preventivo:** Rodar a verificação da área (`manage.py check` pro backend, `npm run build` pro frontend) para não subir código quebrado.
2. **Commit & Push:**
   - Fazer o commit semântico na branch atual e `git push`.
   - Se o **Kauê Loreno (Tech Lead)** autorizar explicitamente merge/push para a `main`, consolidar na `main` e subir para os remotes configurados. Caso contrário, orientar a abertura de Pull Request apontando para a `main`.

---

## 7. Protocolo de Criação de Apresentações e Slides (Método das 3 Camadas)

Sempre que o Kauê pedir a criação ou ajuste de uma apresentação, pitch deck ou seminário, **a primeira ação obrigatória da IA é aplicar e guiar o processo pelo Método das 3 Camadas** (detalhado em `docs/apresentacoes/metodologia-3-camadas-apresentacoes.md`):
1. **Camada 1 (Roteiro & Narrativa Crua):** Fechar 100% da história, dores, métricas e dados matemáticos em texto puro (Markdown). Nunca abrir PowerPoint nem pedir geração de slides para IA antes disso estar travado.
2. **Camada 2 (Wireframe de Informação):** Mapear a função e anatomia de dados de cada slide (quais têm números gigantes, quais têm cards empilhados, equações ou tabelas).
3. **Camada 3 (Design System & Render Visual):** Aplicar a casca estética (cards 3D com sombra flutuante, capa temática escura, breadcrumbs de navegação superior com destaque da seção ativa) através de prompts estruturados para IA de slides ou geração de PPTX.

