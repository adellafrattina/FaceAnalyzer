@echo off
set /p uuid=Inserisci UUID:
curl "https://raspoberta.duckdns.org/result?image_id=%uuid%"
pause
