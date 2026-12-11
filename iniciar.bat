@echo off
setlocal
title Examen - Canchas
cd /d "%~dp0"

rem ---------------------------------------------------------------- 1. No correr desde el pendrive
set "UNIDAD=%~d0"
set "TIPO="
for /f "usebackq delims=" %%t in (`powershell -NoProfile -Command "try { (Get-Volume -DriveLetter '%UNIDAD:~0,1%' -ErrorAction Stop).DriveType } catch { '' }"`) do set "TIPO=%%t"
if /i "%TIPO%"=="Removable" goto en_pendrive

rem ---------------------------------------------------------------- 2. Python 3.10 a 3.14
set "PY="
rem Solo Python oficial de Windows (descarta MSYS2/MinGW/Cygwin, que no sirven) y version 3.10 a 3.14
set "CHEQUEO=import sys, sysconfig; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 14) and sysconfig.get_platform().startswith('win') else 1)"
set "PIP_BREAK_SYSTEM_PACKAGES=1"
for %%v in (3.12 3.13 3.11 3.14 3.10) do if not defined PY py -%%v -c "%CHEQUEO%" >nul 2>nul && set "PY=py -%%v"
if defined PY goto hay_python
python -c "%CHEQUEO%" >nul 2>nul
if not errorlevel 1 set "PY=python"
if not defined PY goto sin_python
:hay_python

rem ---------------------------------------------------------------- 3. Node.js (si no esta en el PATH, buscarlo)
where node >nul 2>nul
if not errorlevel 1 goto hay_node
call :agregar_node "%NVM_SYMLINK%"
call :agregar_node "%ProgramFiles%\nodejs"
call :agregar_node "%ProgramFiles(x86)%\nodejs"
call :agregar_node "%LOCALAPPDATA%\Programs\nodejs"
call :agregar_node "%USERPROFILE%\nodejs"
where node >nul 2>nul
if errorlevel 1 goto sin_node
echo Node.js encontrado fuera del PATH, se agrego para esta ejecucion.
:hay_node

rem ---------------------------------------------------------------- 4. backend\.env
if exist "backend\.env" goto venv
copy "backend\.env.example" "backend\.env" >nul
echo Se creo backend\.env con usuario postgres y clave postgres.
echo Si tu PostgreSQL usa otra clave, cambiala en backend\.env y volve a correr este archivo.
echo.

rem ---------------------------------------------------------------- 5. Backend: venv + paquetes (primero sin internet)
:venv
rem pip se usa desde su .whl (viene en paquetes_windows): no depende de que el Python de la compu tenga pip
set "PIPCMD=-m pip"
for %%f in ("backend\paquetes_windows\pip-*.whl") do set "PIPCMD=%%~f/pip"
rem La marca .instalado se crea solo si pip termino bien: si falta, se reinstala desde cero
if exist "backend\venv\.instalado" goto back_venv
if exist "backend\paquetes_instalados\.instalado" goto back_sin_venv
if exist "backend\venv" echo Se encontro una instalacion incompleta de Python, se vuelve a hacer...
if exist "backend\venv" rmdir /s /q "backend\venv"
if exist "backend\venv" goto error_venv_bloqueado
echo Creando el entorno virtual de Python, solo la primera vez...
%PY% -m venv --without-pip backend\venv
if errorlevel 1 goto sin_venv
if not exist "backend\venv\Scripts\python.exe" goto sin_venv
echo Instalando paquetes de Python desde la carpeta del examen (sin internet)...
backend\venv\Scripts\python.exe %PIPCMD% install --no-index --find-links backend\paquetes_windows -r backend\requirements.txt
if not errorlevel 1 goto pip_ok
echo No se pudo instalar sin internet. Probando por internet...
backend\venv\Scripts\python.exe %PIPCMD% install -r backend\requirements.txt
if errorlevel 1 goto error_pip
:pip_ok
backend\venv\Scripts\python.exe -c "import uvicorn, fastapi, sqlalchemy, pg8000, pydantic_settings, email_validator"
if errorlevel 1 goto error_pip
echo ok> "backend\venv\.instalado"

:back_venv
echo Levantando backend en http://localhost:8000 ...
start "Backend - Examen" /D "%~dp0backend" cmd /k venv\Scripts\python.exe -m uvicorn src.app:app --reload --port 8000
goto frontend

rem ---- Plan B: si no se puede crear el venv (antivirus, Python incompleto), se instala en una carpeta
:sin_venv
echo.
echo No se pudo crear el entorno virtual (venv). Plan B: instalar los paquetes en backend\paquetes_instalados
echo usando este Python:
%PY% -c "import sys; print('   ' + sys.executable + '  (' + sys.version.split()[0] + ')')"
echo.
if exist "backend\venv" rmdir /s /q "backend\venv"
if exist "backend\paquetes_instalados" rmdir /s /q "backend\paquetes_instalados"
%PY% %PIPCMD% install --no-index --find-links backend\paquetes_windows --target backend\paquetes_instalados -r backend\requirements.txt
if not errorlevel 1 goto target_ok
echo No se pudo instalar sin internet. Probando por internet...
%PY% %PIPCMD% install --target backend\paquetes_instalados -r backend\requirements.txt
if errorlevel 1 goto error_sin_venv
:target_ok
set "PYTHONPATH=%~dp0backend\paquetes_instalados"
%PY% -c "import uvicorn, fastapi, sqlalchemy, pg8000, pydantic_settings, email_validator"
if errorlevel 1 goto error_sin_venv
echo ok> "backend\paquetes_instalados\.instalado"

:back_sin_venv
set "PYTHONPATH=%~dp0backend\paquetes_instalados"
echo Levantando backend en http://localhost:8000 (sin venv) ...
start "Backend - Examen" /D "%~dp0backend" cmd /k %PY% -m uvicorn src.app:app --reload --port 8000

:frontend
rem ---------------------------------------------------------------- 6. Frontend: node_modules (primero del zip)
if exist "frontend\node_modules\next\dist\bin\next" goto front
if not exist "frontend\node_modules_windows.zip" goto npm_install
echo Descomprimiendo las dependencias del frontend, solo la primera vez (tarda un poco)...
tar -xf "frontend\node_modules_windows.zip" -C frontend
if exist "frontend\node_modules\next\dist\bin\next" goto front
echo No se pudo descomprimir. Probando npm install por internet...
:npm_install
where npm >nul 2>nul
if errorlevel 1 goto sin_node
pushd frontend
call npm install
popd

:front
echo Levantando frontend en http://localhost:3000 ...
start "Frontend - Examen" /D "%~dp0frontend" cmd /k node node_modules\next\dist\bin\next dev -p 3000

echo Esperando a que arranquen...
timeout /t 15 /nobreak >nul
start "" http://localhost:3000
start "" http://localhost:8000/docs

echo.
echo Listo. Para frenar todo, cerrar las ventanas "Backend - Examen" y "Frontend - Examen".
pause
exit /b 0

:en_pendrive
echo.
echo Estas ejecutando el examen desde el pendrive.
echo Copia la carpeta ExamenCanchas al Escritorio y ejecuta iniciar.bat desde ahi.
echo.
pause
exit /b 1

:sin_python
echo No se encontro un Python 3.10 a 3.14 de python.org.
echo (El Python de MSYS2/MinGW, que viene con Git o Code::Blocks, no sirve.)
echo Instalar Python 3.12 de https://www.python.org/downloads/ tildando "Add python.exe to PATH".
echo (al instalar, tildar "Add python.exe to PATH")
pause
exit /b 1

:sin_node
echo No se encontro Node.js.
echo  - Si recien lo instalaste: cerra sesion o reinicia la PC y volve a probar.
echo  - Si no: instalar Node 20 o superior desde https://nodejs.org (dejar tildado "Add to PATH").
echo  - Si usas nvm: correr "nvm use" con alguna version instalada.
pause
exit /b 1

:agregar_node
if "%~1"=="" exit /b 0
if exist "%~1\node.exe" set "PATH=%~1;%PATH%"
exit /b 0

:error_venv
echo.
echo No se pudo crear el entorno virtual de Python en:
echo    %CD%\backend\venv
echo Python usado: %PY%
%PY% -c "import sys; print('   ' + sys.executable + '  (' + sys.version.split()[0] + ')')"
echo.
echo Probar:
echo  - Mover la carpeta ExamenCanchas a C:\ExamenCanchas y correr iniciar.bat desde ahi
echo    (evita OneDrive, acentos en la ruta y rutas largas).
echo  - Si el antivirus mostro un aviso sobre python.exe, permitirlo.
if exist "backend\venv" rmdir /s /q "backend\venv"
pause
exit /b 1

:error_venv_bloqueado
echo No se pudo borrar backend\venv (algun archivo esta en uso).
echo Cerra la ventana "Backend - Examen" (y VS Code si lo tenes abierto) y volve a correr este archivo.
pause
exit /b 1

:error_sin_venv
echo.
echo Tampoco se pudieron instalar los paquetes sin venv. Revisar el error de arriba.
echo  - Si el error es de Python (no de los paquetes): reinstalar Python 3.12 desde python.org
echo    tildando "Add python.exe to PATH" y dejando todas las opciones por defecto.
echo  - Si el antivirus mostro un aviso, permitir Python y volver a correr este archivo.
if exist "backend\paquetes_instalados" rmdir /s /q "backend\paquetes_instalados"
pause
exit /b 1

:error_pip
echo Fallo la instalacion de dependencias de Python. Revisar el error de arriba.
rmdir /s /q backend\venv
pause
exit /b 1
