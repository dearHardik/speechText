# # Make sure to first install 'apt install portaudio19-dev' (Debian/Ubuntu) or 'brew install portaudio' (MacOS)
# # Then, install the assemblyai package by executing the command 'pip install "assemblyai[extras]"'

# import asyncio
# import base64
# import json
# import logging
# from typing import Type
# import ssl
# import certifi

# import assemblyai as aai
# import uvicorn
# from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
# from fastapi.responses import HTMLResponse
# from fastapi.templating import Jinja2Templates
# from assemblyai.streaming.v3 import (
#     BeginEvent,
#     StreamingClient,
#     StreamingClientOptions,
#     StreamingError,
#     StreamingEvents,
#     StreamingParameters,
#     StreamingSessionParameters,
#     TerminationEvent,
#     TurnEvent,
# )
# import os
# from dotenv import load_dotenv
# load_dotenv()

# api_key = os.getenv("ASSEMBLYAI_API_KEY")  # Replace with your chosen API key, this is the "default" account api key

# import ssl
# import certifi

# original_create_default_context = ssl.create_default_context

# def patched_create_default_context(*args, **kwargs):
#     kwargs['cafile'] = certifi.where()
#     return original_create_default_context(*args, **kwargs)

# ssl.create_default_context = patched_create_default_context


# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# app = FastAPI()
# seen_word_starts = set()

# def on_begin(self: Type[StreamingClient], event: BeginEvent):
#     print(f"Session started: {event.id}")


# def on_turn(self: StreamingClient, event: TurnEvent):
#     global active_websocket, main_loop, seen_word_starts

#     if not active_websocket or not main_loop:
#         return

#     # 🔹 1. Send finalized words as they come
#     for word in event.words:
#         if word.word_is_final and word.start not in seen_word_starts:
#             seen_word_starts.add(word.start)
#             asyncio.run_coroutine_threadsafe(
#                 active_websocket.send_text(json.dumps({
#                     "type": "word",
#                     "value": word.text
#                 })),
#                 main_loop
#             )

#     # 🔸 2. At end of sentence, send corrected transcript
#     if event.end_of_turn and event.turn_is_formatted:
#         asyncio.run_coroutine_threadsafe(
#             active_websocket.send_text(json.dumps({
#                 "type": "final",
#                 "value": event.transcript 
#             })),
#             main_loop
#         )
#         seen_word_starts.clear()



# def on_terminated(self: Type[StreamingClient], event: TerminationEvent):
#     print(
#         f"Session terminated: {event.audio_duration_seconds} seconds of audio processed"
#     )


# def on_error(self: Type[StreamingClient], error: StreamingError):
#     print(f"Error occurred: {error}")

# async def transcript_socket(websocket: WebSocket):

#     global active_websocket, main_loop
#     active_websocket = websocket
#     main_loop = asyncio.get_running_loop()  # ✅ store main event loop
#     await websocket.accept()
#     try:
#         client = StreamingClient(
#             StreamingClientOptions(
#                 api_key=api_key,
#             )
#         )

#         client.on(StreamingEvents.Begin, on_begin)
#         client.on(StreamingEvents.Turn, on_turn)
#         client.on(StreamingEvents.Termination, on_terminated)
#         client.on(StreamingEvents.Error, on_error)

#         print("step 1 pass")

#         client.connect(
#             StreamingParameters(
#                 sample_rate=16000,
#                 format_turns=True,
#                 model="universal-streaming"
#             )
#         )

#         print("step 2 pass")

#         async def send_task():
#             try:
#                 while True:
#                     data = await websocket.receive_bytes()  # ✅ FIXED: receive raw binary
#                     client.stream(data)
#             except WebSocketDisconnect:
#                 print("WebSocket disconnected.")
#             finally:
#                 client.disconnect(terminate=True)


#         await send_task()

#     except WebSocketDisconnect as disc:
#         print(f'websocket disconnected error: {disc}')

#     except Exception as e:
#         print(f"Error occurred: {e}")



# @app.get("/")
# async def root(request: Request):
#     with open("templates/index.html", "r") as f:
#         return HTMLResponse(f.read())


# @app.websocket("/ws")
# async def websocket_endpoint(websocket: WebSocket):
#     await transcript_socket(websocket)

# if __name__ == "__main__":
#     uvicorn.run("app:app", host="0.0.0.0", port=5001)


# Make sure to first install 'apt install portaudio19-dev' (Debian/Ubuntu) or 'brew install portaudio' (MacOS)
# Then, install the assemblyai package by executing the command 'pip install "assemblyai[extras]"'

import asyncio
import base64
import json
import logging
from typing import Type
import ssl
import certifi

import assemblyai as aai
import uvicorn
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from assemblyai.streaming.v3 import (
    BeginEvent,
    StreamingClient,
    StreamingClientOptions,
    StreamingError,
    StreamingEvents,
    StreamingParameters,
    StreamingSessionParameters,
    TerminationEvent,
    TurnEvent,
)
import os
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("ASSEMBLYAI_API_KEY")

# Ensure certifi is used for SSL context
original_create_default_context = ssl.create_default_context
def patched_create_default_context(*args, **kwargs):
    kwargs['cafile'] = certifi.where()
    return original_create_default_context(*args, **kwargs)
ssl.create_default_context = patched_create_default_context

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()


async def transcript_socket(websocket: WebSocket):
    await websocket.accept()
    seen_word_starts = set()
    main_loop = asyncio.get_running_loop()

    try:
        client = StreamingClient(
            StreamingClientOptions(api_key=api_key)
        )

        def on_begin(_client: StreamingClient, event: BeginEvent):
            print(f"[{id(websocket)}] Session started: {event.id}")

        def on_turn(_client: StreamingClient, event: TurnEvent):
            for word in event.words:
                if word.word_is_final and word.start not in seen_word_starts:
                    seen_word_starts.add(word.start)
                    asyncio.run_coroutine_threadsafe(
                        websocket.send_text(json.dumps({
                            "type": "word",
                            "value": word.txt
                        })),
                        main_loop
                    )
            if event.end_of_turn and event.turn_is_formatted:
                asyncio.run_coroutine_threadsafe(
                    websocket.send_text(json.dumps({
                        "type": "final",
                        "value": event.transcript
                    })),
                    main_loop
                )
                seen_word_starts.clear()

        def on_terminated(_client: StreamingClient, event: TerminationEvent):
            print(f"[{id(websocket)}] Session terminated after {event.audio_duration_seconds}s")

        def on_error(_client: StreamingClient, error: StreamingError):
            print(f"[{id(websocket)}] Error: {error}")

        client.on(StreamingEvents.Begin, on_begin)
        client.on(StreamingEvents.Turn, on_turn)
        client.on(StreamingEvents.Termination, on_terminated)
        client.on(StreamingEvents.Error, on_error)

        client.connect(
            StreamingParameters(
                sample_rate=16000,
                format_turns=True,
                model="universal-streaming"
            )
        )

        async def receive_audio():
            try:
                while True:
                    data = await websocket.receive_bytes()
                    client.stream(data)
            except WebSocketDisconnect:
                print(f"[{id(websocket)}] WebSocket disconnected.")
            finally:
                client.disconnect(terminate=True)

        await receive_audio()

    except WebSocketDisconnect as disc:
        print(f"[{id(websocket)}] WebSocket disconnect: {disc}")
    except Exception as e:
        print(f"[{id(websocket)}] Error: {e}")


@app.get("/")
async def root(request: Request):
    with open("templates/index.html", "r") as f:
        return HTMLResponse(f.read())


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await transcript_socket(websocket)


if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=5001)
