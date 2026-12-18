@echo off
echo Menutup Antigravity 2.0 Desktop...
taskkill /F /IM Antigravity.exe >nul 2>&1
ping -n 3 127.0.0.1 >nul

set RES=C:\Users\mifta\AppData\Local\Programs\antigravity\resources
if exist "%RES%\app.asar.bak" (
    for /L %%i in (1,1,10) do (
        copy /Y "%RES%\app.asar.bak" "%RES%\app.asar" >nul 2>&1
        if not errorlevel 1 goto done
        ping -n 2 127.0.0.1 >nul
    )
)
:done
echo Membuka kembali Antigravity 2.0 Desktop...
start "" "C:\Users\mifta\AppData\Local\Programs\antigravity\Antigravity.exe"
