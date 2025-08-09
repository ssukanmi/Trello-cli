import os
from typing import Optional

# Manages Trello API authentication credentials.
class TrelloAuth:
    
    # Initialize TrelloAuth with API key and token.
    def __init__(self, api_key: Optional[str] = None, token: Optional[str] = None):
        self.api_key = api_key or self._get_api_key()
        self.token = token or self._get_token()
        
        if not self.api_key or not self.token:
            raise ValueError("Trello API key and token are required")
    
    # Get API key from environment variable or prompt user.
    def _get_api_key(self) -> Optional[str]:
        api_key = os.getenv("TRELLO_API_KEY")
        if not api_key:
            print("Trello API Key not found.")
            print("Get your API key from: https://trello.com/app-key")
            api_key = input("Enter your Trello API Key: ").strip()
        return api_key
    
    # Get token from environment variable or prompt user.
    def _get_token(self) -> Optional[str]:
        token = os.getenv("TRELLO_TOKEN")
        if not token:
            print("Trello Token not found.")
            print(f"Get your token from: https://trello.com/1/authorize?expiration=30days&name=TrelloCLI&scope=read,write&response_type=token&key={self.api_key}")
            token = input("Enter your Trello Token: ").strip()
        return token
    
    # Get authentication parameters for API requests.
    def get_auth_params(self) -> dict[str, str|None]:
        return {
            "key": self.api_key,
            "token": self.token
        }
    
    # Validate that credentials are properly formatted.
    def validate_credentials(self) -> bool:
        return (
            bool(self.api_key) and 
            bool(self.token) and 
            len(self.api_key) == 32 and 
            len(self.token) == 64
        )
    