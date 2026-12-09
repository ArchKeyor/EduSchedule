@echo off
chcp 65001 > nul
echo ========================================================
echo  EduSchedule / TimeTabling UGB - Carga Oficial do Professor
echo ========================================================
echo.

cd /d "%~dp0\.."

REM 1. Verificar .venv
if not exist ".venv" (
    echo [1/4] Criando ambiente virtual Python...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    echo Instalando dependencias do backend...
    pip install -r backend\requirements.txt
) else (
    echo [1/4] Ambiente virtual Python encontrado.
    call .venv\Scripts\activate.bat
)

REM 1.1 Verificar dependencias do frontend (se Node/npm estiver instalado)
where npm >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    if not exist "frontend\node_modules" (
        echo Instalando dependencias do frontend (npm install)...
        pushd frontend && call npm install && popd
    )
    set HAS_NPM=1
) else (
    echo [AVISO] Node.js/npm nao encontrado. Django servira o frontend pre-compilado (spa_build).
    set HAS_NPM=0
)

REM 2. Migracoes e Seed Oficial EDS
echo [2/4] Executando migracoes e seed oficial do professor (EDS)...
python backend\manage.py migrate --noinput
python backend\manage.py seed_data --scenario=eds

REM 3. Iniciar Backend em nova janela
echo [3/4] Iniciando backend Django na porta 8000...
start "TimeTabling Backend (Django)" cmd /k "cd /d "%~dp0\.." && call .venv\Scripts\activate.bat && python backend\manage.py runserver 127.0.0.1:8000"

REM 4. Iniciar Frontend em nova janela (ou abrir SPA servida pelo Django)
if "%HAS_NPM%"=="1" (
    echo [4/4] Iniciando frontend Vite na porta 5173...
    start "TimeTabling Frontend (React)" cmd /k "cd /d "%~dp0\..\frontend" && npm run dev"
    echo.
    echo ========================================================
    echo  Ambiente 100%% ativo com as turmas do professor!
    echo  Frontend UI: http://localhost:5173/
    echo  Backend API: http://127.0.0.1:8000/api/
    echo ========================================================
    timeout /t 5 > nul
    start http://localhost:5173/
) else (
    echo [4/4] Abrindo SPA pre-compilada via Django na porta 8000...
    echo.
    echo ========================================================
    echo  Ambiente 100%% ativo (modo Django SPA)!
    echo  App UI:      http://127.0.0.1:8000/
    echo  Backend API: http://127.0.0.1:8000/api/
    echo ========================================================
    timeout /t 3 > nul
    start http://127.0.0.1:8000/
)
pause
