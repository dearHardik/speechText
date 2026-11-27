@echo off
REM Activate the virtual environment
CALL C:\inetpub\wwwroot\Prajwal\Speech_to_text_streaming\venv\Scripts\activate.bat

REM Run the ASGI app with Uvicorn
python -m uvicorn app:app --host 0.0.0.0 --port 5001 --ssl-keyfile="C:/inetpub/wwwroot/Prajwal/maximeyes-pem/key.pem" --ssl-certfile="C:/inetpub/wwwroot/Prajwal/maximeyes-pem/cert.pem"