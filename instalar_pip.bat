@echo off
setlocal
title Instalar pip y paquetes (sin internet)
cd /d "%~dp0"
rem Para compus cuyo Python no tiene pip: instala pip desde el pendrive y despues los paquetes del backend.
rem Despues de esto, iniciar.bat ya funciona normalmente.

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
echo Python usado:
%PY% -c "import sys; print('   ' + sys.executable + '  (' + sys.version.split()[0] + ')')"

set "WHL="
for %%f in ("backend\paquetes_windows\pip-*.whl") do set "WHL=%%~f"
if not defined WHL goto sin_whl

echo.
echo 1/2 Instalando pip...
%PY% "%WHL%/pip" install --user --no-index "%WHL%"
if errorlevel 1 goto error
%PY% -m pip --version
if errorlevel 1 goto error

echo.
echo 2/2 Instalando los paquetes del backend...
%PY% -m pip install --user --no-index --find-links backend\paquetes_windows -r backend\requirements.txt
if errorlevel 1 goto error
%PY% -c "import uvicorn, fastapi, sqlalchemy, pg8000, pydantic_settings, email_validator"
if errorlevel 1 goto error

if exist "backend\venv" rmdir /s /q "backend\venv"
if exist "backend\paquetes_instalados" rmdir /s /q "backend\paquetes_instalados"
echo.
echo Listo: pip y los paquetes quedaron instalados. Ahora hace doble clic en iniciar.bat
pause
exit /b 0

:sin_python
echo No se encontro un Python 3.10 a 3.14 de python.org.
echo (El Python de MSYS2/MinGW, que viene con Git o Code::Blocks, no sirve.)
echo Instalar Python 3.12 de https://www.python.org/downloads/ tildando "Add python.exe to PATH".
pause
exit /b 1

:sin_whl
echo No se encontro backend\paquetes_windows\pip-*.whl. Volve a copiar la carpeta ExamenCanchas del pendrive.
pause
exit /b 1

:error
echo.
echo Fallo la instalacion. Sacale una foto a esta ventana.
pause
exit /b 1
