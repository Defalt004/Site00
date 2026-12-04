@echo off
setlocal
title Ana e Lucas - previa local
pushd "%~dp0" || goto :falha_pasta

set "PORTA=4190"
set "CLINICA_PORT=%PORTA%"
set "URL=http://127.0.0.1:%PORTA%/"

where node.exe >nul 2>&1 || goto :sem_node
where npm.cmd >nul 2>&1 || goto :sem_node

rem Se a previa ja estiver rodando, apenas abre o navegador.
powershell.exe -NoProfile -Command "try { (Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 '%URL%').StatusCode | Out-Null; exit 0 } catch { exit 1 }" >nul 2>&1
if not errorlevel 1 goto :ja_rodando

if not exist "node_modules\.bin\next.cmd" (
    echo Instalando as dependencias de Ana e Lucas. Isso so acontece na primeira vez...
    call npm.cmd ci
    if errorlevel 1 goto :falha_dependencias
)

if not exist "dist\index.html" (
    echo Compilando Ana e Lucas. Pode levar alguns minutos...
    call npm.cmd run build
    if errorlevel 1 goto :falha_build
)

if not defined ABRIR_SEM_NAVEGADOR (
    start "" /min powershell.exe -NoProfile -WindowStyle Hidden -Command "for ($i = 0; $i -lt 60; $i++) { try { Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 '%URL%' | Out-Null; Start-Process '%URL%'; break } catch { Start-Sleep -Seconds 1 } }"
)

echo.
echo Ana e Lucas em %URL%
echo O navegador abre sozinho quando a previa estiver pronta.
echo Para encerrar, feche esta janela ou pressione Ctrl+C.
echo.
call npm.cmd start
if errorlevel 1 goto :falha_previa
popd
exit /b 0

:ja_rodando
echo A previa ja esta rodando em %URL%
if not defined ABRIR_SEM_NAVEGADOR start "" "%URL%"
popd
exit /b 0

:sem_node
echo Node.js ou npm nao encontrado. Instale o Node.js 22 e abra este arquivo novamente.
goto :falha
:falha_dependencias
echo Nao foi possivel instalar as dependencias. Confira a conexao com a internet.
goto :falha
:falha_build
echo Nao foi possivel compilar o site. Confira o erro acima.
goto :falha
:falha_previa
echo Nao foi possivel iniciar a previa local. Se a porta %PORTA% estiver ocupada, encerre o outro programa e tente de novo.
:falha
popd
if not defined ABRIR_SEM_NAVEGADOR pause
exit /b 1
:falha_pasta
echo Nao foi possivel abrir a pasta do site.
if not defined ABRIR_SEM_NAVEGADOR pause
exit /b 1
