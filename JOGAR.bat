@echo off
setlocal
cd /d "%~dp0"
set "V=Godot_v4.7.2-stable_win64"
set "SOMA=83decd58fdf67b9d657958a1ae6bf1929c20785315a81effe245874cdc57acb709bf868e00778a96984338c1b29dafdb453c6847747694621c6ecf5da2259993"
set "G=D:\ferramentas\godot-4.7.2\%V%.exe"
if defined SEM_GODOT_LOCAL set "G=nenhum"
if exist "%G%" goto importar
set "G=%~dp0godot\%V%.exe"
if exist "%G%" goto importar

echo Baixando o Godot 4.7.2 do site oficial. So acontece na primeira vez.
if not exist godot mkdir godot
curl.exe -L --fail -o "godot\godot.zip" "https://github.com/godotengine/godot/releases/download/4.7.2-stable/%V%.exe.zip"
if errorlevel 1 goto erro
certutil -hashfile "godot\godot.zip" SHA512 | findstr /i "%SOMA%" >nul
if errorlevel 1 goto erro
"%SystemRoot%\System32\tar.exe" -xf "godot\godot.zip" -C godot
if errorlevel 1 goto erro
del "godot\godot.zip"
if not exist "%G%" goto erro

:importar
if exist ".godot\pronto.txt" goto jogar
echo Preparando os modelos. So acontece na primeira vez, leva um ou dois minutos.
start "" /wait "%G%" --headless --path "%~dp0." --import
if errorlevel 1 goto erro
echo ok> ".godot\pronto.txt"

:jogar
if defined SO_PREPARAR exit /b 0
start "" "%G%" --path "%~dp0."
exit /b 0

:erro
echo.
echo Nao deu certo. Confira a internet e abra de novo.
if exist "godot\godot.zip" del "godot\godot.zip"
pause
exit /b 1
