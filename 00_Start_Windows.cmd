@echo off
setlocal
title Kyowon HRD x AI - Windows local lesson
cd /d "%~dp0"
for /f "delims=" %%P in ('powershell.exe -NoProfile -Command "[Environment]::GetEnvironmentVariable('Path','Machine')+';'+[Environment]::GetEnvironmentVariable('Path','User')"') do set "PATH=%%P"
set "HRD_PYTHON=py -3.11"
%HRD_PYTHON% -c "import sys; assert sys.version_info >= (3,9)" >nul 2>&1
if not errorlevel 1 goto python_ready
set "HRD_PYTHON=py -3"
%HRD_PYTHON% -c "import sys; assert sys.version_info >= (3,9)" >nul 2>&1
if not errorlevel 1 goto python_ready
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
  set HRD_PYTHON="%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
  goto python_ready
)
echo Python 3.11 or 3.12 is required to open the local workshop.
echo Install Python from https://www.python.org/downloads/windows/ and try again.
echo The online workshop is available at https://01chungee10.github.io/HRDLecture/
if /i not "%~1"=="--check" pause
exit /b 1
:python_ready
if /i "%~1"=="--check" goto check_tools
echo Kyowon HRD x AI workshop - checking files and opening the shared lesson
echo Keep the server window open during the workshop. Press Ctrl+C to stop.
%HRD_PYTHON% -c "from pathlib import Path; import runpy,sys; p=next(Path('.').glob('00_*/14_*.py'),None); sys.exit('Practice checker is missing. Download the complete workshop.') if p is None else None; sys.argv=[str(p),'--open']; runpy.run_path(str(p),run_name='__main__')"
set "HRD_RESULT=%ERRORLEVEL%"
if not "%HRD_RESULT%"=="0" pause
exit /b %HRD_RESULT%
:check_tools
%HRD_PYTHON% -c "from pathlib import Path; import runpy,sys; p=next(Path('.').glob('00_*/14_*.py'),None); sys.exit('Practice checker is missing. Download the complete workshop.') if p is None else None; sys.argv=[str(p)]; runpy.run_path(str(p),run_name='__main__')"
set "HRD_FILE_RESULT=%ERRORLEVEL%"
echo.
echo Program and account checks - separate from the file result above:
%HRD_PYTHON% --version
git --version
node --version
call npm.cmd --version
call codex.cmd --version
call codex.cmd login status
echo.
echo ChatGPT desktop app:
powershell.exe -NoProfile -Command "if (Get-StartApps | Where-Object {$_.Name -eq 'ChatGPT'}) {'ChatGPT installed'} else {'ChatGPT not detected - https://chatgpt.com/download/'}"
echo.
echo Office desktop apps:
for %%A in (EXCEL OUTLOOK POWERPNT WINWORD) do (
  if exist "%ProgramFiles%\Microsoft Office\root\Office16\%%A.EXE" (echo %%A installed) else (echo %%A not detected in the standard Office folder)
)
echo.
echo File verification exit code: %HRD_FILE_RESULT%
echo Account sign-in and any required API permissions must be checked separately.
exit /b %HRD_FILE_RESULT%
