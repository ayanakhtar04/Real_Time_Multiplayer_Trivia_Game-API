from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, HTTPException
from sqlalchemy.orm import Session
from .game_manager import game_manager
import json
from ... import crud
from ...database import get_db

router = APIRouter()

@router.websocket("/ws/game/{game_id}/{player_name}")
async def websocket_endpoint(websocket: WebSocket, game_id: str, player_name: str, db: Session = Depends(get_db)):
    await websocket.accept()

    if not game_manager.add_player(game_id, player_name, websocket):
        await websocket.close(code=1000)
        return

    try:
        await game_manager.broadcast(game_id, {"type": "player_joined", "player_name": player_name})

        while True:
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                message_type = message.get("type")

                if message_type == "submit_answer":
                    # TODO: Implement answer checking logic here
                    pass

                # Handle other message types as needed
            except json.JSONDecodeError:
                print("Invalid JSON received")
            except Exception as e:
                print(f"Error handling message: {e}")

    except WebSocketDisconnect:
        game_manager.remove_player(game_id, player_name, websocket)
        await game_manager.broadcast(game_id, {"type": "player_left", "player_name": player_name})
    except Exception as e:
        print(f"WebSocket error: {e}")
