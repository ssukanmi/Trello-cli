import unittest
from auth import TrelloAuth
from api_client import TrelloAPIClient
from trello_service import TrelloService
from typer.testing import CliRunner
from cli import app, parse_optional_string, parse_labels 


class TestTrelloAuth(unittest.TestCase):
    
    def setUp(self):
        # Sample API key and token.
        self.valid_api_key = "k" * 32
        self.valid_token = "t" * 64
    
    def test_init_with_valid_credentials(self):
        auth = TrelloAuth(self.valid_api_key, self.valid_token)
        self.assertEqual(auth.api_key, self.valid_api_key)
        self.assertEqual(auth.token, self.valid_token)
    
    def test_get_auth_params(self):
        auth = TrelloAuth(self.valid_api_key, self.valid_token)
        params = auth.get_auth_params()
        expected = {"key": self.valid_api_key, "token": self.valid_token}
        self.assertEqual(params, expected)
    
    def test_validate_credentials_valid(self):
        auth = TrelloAuth(self.valid_api_key, self.valid_token)
        self.assertTrue(auth.validate_credentials())
    
    def test_validate_invalid_credentials(self):
        auth = TrelloAuth("invalid", "invalid")
        self.assertFalse(auth.validate_credentials())


class TestTrelloAPIClientIntegration(unittest.TestCase):
    
    def setUp(self):
        # Set up test client with real credentials.
        try:
            self.auth = TrelloAuth()
            self.client = TrelloAPIClient(self.auth)
            self.skip_integration = False
        except ValueError:
            self.skip_integration = True
    
    def test_get_boards(self):
        if self.skip_integration:
            self.skipTest("No Trello credentials available")
        
        boards = self.client.get_boards()
        self.assertIsInstance(boards, list)
        if boards:
            print(f"Found {len(boards)} board(s)")
    
    def test_get_board_by_name(self):
        if self.skip_integration:
            self.skipTest("No Trello credentials available")
        
        boards = self.client.get_boards()
        if not boards:
            self.skipTest("No boards available")
        
        # Test with existing board name
        board_name= str(boards[0].get("name"))
        found_board = self.client.get_board_by_name(board_name)
        self.assertIsNotNone(found_board)
        if found_board:
            self.assertEqual(found_board.get("name"), board_name)
        print(f"Found board by name: {board_name}")
        
        # Test with non-existing board name
        nonexistent_board = self.client.get_board_by_name("NonExistentBoardName123")
        self.assertIsNone(nonexistent_board)
        
    
    def test_get_board_lists(self):
        if self.skip_integration:
            self.skipTest("No Trello credentials available")
        
        boards = self.client.get_boards()
        if not boards:
            self.skipTest("No boards available")
        
        lists = self.client.get_board_lists(str(boards[0].get("id")))
        self.assertIsInstance(lists, list)
        print(f"Found {len(lists)} lists")

    def test_get_board_labels(self):
        if self.skip_integration:
            self.skipTest("No Trello credentials available")
        
        boards = self.client.get_boards()
        if not boards:
            self.skipTest("No boards available")
        
        labels = self.client.get_board_labels(str(boards[0].get("id")))
        self.assertIsInstance(labels, list)
        print(f"Found {len(labels)} labels")
    
    def test_get_board_cards(self):
        if self.skip_integration:
            self.skipTest("No Trello credentials available")
        
        boards = self.client.get_boards()
        if not boards:
            self.skipTest("No boards available")
        
        cards = self.client.get_board_cards(str(boards[0].get("id")))
        self.assertIsInstance(cards, list)
        print(f"Found {len(cards)} cards")
    
    def test_get_card_by_name(self):
        if self.skip_integration:
            self.skipTest("No Trello credentials available")
        
        boards = self.client.get_boards()
        if not boards:
            self.skipTest("No boards available")
        
        cards = self.client.get_board_cards(str(boards[0].get("id")))
        if not cards:
            self.skipTest("No cards available in the first board")
        
        # Test with existing card name
        last_card_name = str(cards[-1].get("name"))
        found_card = self.client.get_card_by_name(str(boards[0].get("id")), last_card_name)
        self.assertIsNotNone(found_card)
        if found_card:
            self.assertEqual(found_card.get("name"), last_card_name)
        print(f"Found card by name: {last_card_name}")
        
        # Test with non-existing card name
        nonexistent_card = self.client.get_card_by_name(str(boards[0].get("id")), "NonExistentCardName123")
        self.assertIsNone(nonexistent_card)


class TestTrelloServiceIntegration(unittest.TestCase):

    def setUp(self):
        # Set up test client and trello service with real credentials.  
        try:
            self.auth = TrelloAuth()
            self.client = TrelloAPIClient(self.auth)
            self.trello_service = TrelloService(self.client)
            self.skip_integration = False
        except ValueError:
            self.skip_integration = True
    
    def test_find_or_create_labels(self):
        if self.skip_integration:
            self.skipTest("No Trello credentials available")
        
        boards = self.client.get_boards()
        if not boards:
            self.skipTest("No boards available")
        
        test_colors = ["red", "blue", "nonexistent_color"]
        results = self.trello_service.find_or_create_labels(str(boards[0].get("name")), test_colors)
        self.assertIsInstance(results, list)
        self.assertEqual(len(results), 3)
        
        # Assert that nonexistent_color has exists=False
        nonexistent_result = next((r for r in results if r.get("color") == "nonexistent_color"), None)
        self.assertIsNotNone(nonexistent_result, "nonexistent_color not found in results")
        if nonexistent_result:
            self.assertFalse(nonexistent_result.get("exists"), "nonexistent_color should have exists=False")
            self.assertIsNone(nonexistent_result.get("id"), "nonexistent_color should have id=None")
    

    def test_get_board_info(self):
        if self.skip_integration:
            self.skipTest("No Trello credentials available")
        
        boards = self.client.get_boards()
        if not boards:
            self.skipTest("No boards available")
        
        info = self.trello_service.get_board_info(str(boards[0].get("name")))
        
        self.assertIsNotNone(info)
        if info:
            self.assertIn("board", info)
            self.assertIn("lists", info)
            self.assertIn("labels", info)
            self.assertIn("cards", info)
            
            # Verify data structure
            self.assertIsInstance(info.get("board"), dict)
            self.assertIsInstance(info.get("lists"), list)
            self.assertIsInstance(info.get("labels"), list)
            self.assertIsInstance(info.get("cards"), list)


class TestCLICommands(unittest.TestCase):
    
    def setUp(self):
        # Set up the CLI runner
        self.runner = CliRunner() 

    def test_parse_optional_string(self):
        self.assertIsNone(parse_optional_string(""))
        self.assertIsNone(parse_optional_string("   "))
        self.assertEqual(parse_optional_string("test"), "test")
        self.assertEqual(parse_optional_string("  test  "), "test")

    def test_parse_labels(self):
        self.assertIsNone(parse_labels(""))
        self.assertIsNone(parse_labels("   "))
        self.assertEqual(parse_labels("red"), ["red"])
        self.assertEqual(parse_labels("red blue green"), ["red", "blue", "green"])
        self.assertEqual(parse_labels(" red  blue  green "), ["red", "blue", "green"])
        self.assertEqual(parse_labels("RED Blue GREEN"), ["red", "blue", "green"])

    def test_workspace_command(self): 
        result = self.runner.invoke(app, ["workspace"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Your Workspace Boards", result.stdout)

    def test_board_info_command(self):
        result = self.runner.invoke(app, ["board", "info", "--board", "My Trello board"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Board Info", result.stdout)
        self.assertIn("Labels", result.stdout)
        self.assertIn("Lists", result.stdout)
        self.assertIn("Cards", result.stdout)

    def test_board_info_command_non_existent_board(self):
        result = self.runner.invoke(app, ["board", "info", "--board", "NonExistentBoard"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("not found", result.stdout)

if __name__ == "__main__":
    unittest.main()
