import uuid
from typing import Dict, List
from fastapi import WebSocket
import json

class GameManager:
    def __init__(self):
        self.games: Dict[str, Dict] = {}

    def create_game(self) -> str:
        game_id = str(uuid.uuid4())
        self.games[game_id] = {
            "game_id": game_id,
            "players": {},  # {player_name: score}
            "active_connections": [],
            "current_question": None,
        }
        return game_id

    def add_player(self, game_id: str, player_name: str, websocket: WebSocket):
        if game_id not in self.games:
            return False

        self.games[game_id]["players"][player_name] = 0
        self.games[game_id]["active_connections"].append(websocket)
        return True

    def remove_player(self, game_id: str, player_name: str, websocket: WebSocket):
        if game_id not in self.games:
            return

        if player_name in self.games[game_id]["players"]:
            del self.games[game_id]["players"][player_name]

        self.games[game_id]["active_connections"].remove(websocket)

    def get_game(self, game_id: str) -> Dict:
        return self.games.get(game_id)

    async def broadcast(self, game_id: str, message: dict):
        game = self.get_game(game_id)
        if not game:
            return

        for connection in game["active_connections"]:
            try:
                await connection.send_text(json.dumps(message))
            except Exception as e:
                print(f"Error broadcasting to a WebSocket: {e}")

    def set_current_question(self, game_id: str, question: dict):
        game = self.get_game(game_id)
        if game:
            game["current_question"] = question

    def get_current_question(self, game_id: str) -> dict:
        game = self.get_game(game_id)
        if game:
            return game["current_question"]
        return None

    def update_score(self, game_id: str, player_name: str, score: int):
        game = self.get_game(game_id)
        if game and player_name in game["players"]:
            game["players"][player_name] += score

    def get_player_scores(self, game_id: str) -> Dict[str, int]:
         game = self.get_game(game_id)
         if game:
            return game["players"]
         return {}



game_manager = GameManager() # Singleton instance
