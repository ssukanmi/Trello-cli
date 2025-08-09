import requests
from typing import Dict, List, Optional, Any
from auth import TrelloAuth


# Handles HTTP requests to Trello API endpoints.
class TrelloAPIClient:
    
    BASE_URL = "https://api.trello.com/1"
    
    # Initialize API client with authentication.
    def __init__(self, auth: TrelloAuth):
        self.auth = auth
        self.session = requests.Session()
        
    # Make request to the Trello API
    def _make_request(self, method: str, endpoint: str, params: Optional[Dict] = None, 
                     data: Optional[Dict] = None) -> Any:
        
        url = f"{self.BASE_URL}/{endpoint}"
        
        # Add authentication parameters
        if params is None:
            params = {}
        params.update(self.auth.get_auth_params())
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                json=data,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise requests.RequestException(f"API request failed: {e}")
    
    # Get all boards for user.
    def get_boards(self) -> List[Dict[str, Any]]:
        return self._make_request("GET", "members/me/boards")
    
    # Get board by Id.
    def get_board(self, board_id: str) -> Optional[Dict[str, Any]]:
        return self._make_request("GET", f"boards/{board_id}")
    
    # Find board by name.
    def get_board_by_name(self, board_name: str) -> Optional[Dict[str, Any]]:
        boards = self.get_boards()
        for board in boards:
            if str(board.get("name")).lower() == board_name.lower():
                return board
        return None
    
    # Get all lists for a board.
    def get_board_lists(self, board_id: str) -> List[Dict[str, Any]]:
        return self._make_request("GET", f"boards/{board_id}/lists")
    
    # Find list by name within a board.
    def get_list_by_name(self, board_id: str, list_name: str) -> Optional[Dict[str, Any]]:
        lists = self.get_board_lists(board_id)
        for board_list in lists:
            if str(board_list.get("name")).lower() == list_name.lower():
                return board_list
        return None
    
    # Get all cards from a board.
    def get_board_cards(self, board_id: str) -> List[Dict[str, Any]]:
        return self._make_request("GET", f"boards/{board_id}/cards")
    
    # Get a specific card by name within a board.
    def get_card_by_name(self, board_id: str, card_name: str) -> Optional[Dict[str, Any]]:
        cards = self.get_board_cards(board_id)
        for card in cards:
            if str(card.get("name")).lower() == card_name.lower():
                return card
        return None
    
    # Create a new card in a list i.e the specified column
    def create_card(self, list_id: str, name: str, desc: Optional[str] = None, label_ids: Optional[List[str]] = None) -> Dict[str, Any]:
        data: Dict[str, Any] = {
            "idList": list_id,
            "name": name
        } 
        if desc:
            data["desc"] = desc
        if label_ids:
            data["idLabels"] = label_ids
            
        return self._make_request("POST", "cards", data=data)
    
    # Create a new label for the board and add it to the given card.
    def create_label_on_card(self, card_id: str, label_color: str) -> Dict[str, Any]:
        data = {
            "color": label_color
        }
        return self._make_request("POST", f"cards/{card_id}/labels", data=data)
    
    # Add a label to a card.
    def add_label_to_card(self, card_id: str, label_id: Optional[str] = None) -> Dict[str, Any]:
        data = {"value": label_id} if label_id else None
        return self._make_request("POST", f"cards/{card_id}/idLabels", data=data)
    
    # Add a comment to a card.
    def add_comment_to_card(self, card_id: str, comment_text: str) -> Dict[str, Any]:
        data = {
            "text": comment_text
        }
        return self._make_request("POST", f"cards/{card_id}/actions/comments", data=data)
    
    # Get all labels for a board.
    def get_board_labels(self, board_id: str) -> List[Dict[str, Any]]:
        return self._make_request("GET", f"boards/{board_id}/labels")
    