from supabase import create_client
import os
from dotenv import load_dotenv
from db_handler import *

load_dotenv()

print("URL:", os.getenv("SUPABASE_URL"))
print("KEY:", os.getenv("SUPABASE_KEY")[:20] + "...")
print("Creating client...")

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
print("Client created!\n")

# Test 1: Register
print("=== Register ===")
result = register_player("123456789", "123456789012345", "TestPlayer", "NA")
print(f"Register success: {result}")

# Test 2: Get player
print("\n=== Get Player ===")
# Register all test players
test_players = [
    ("987654321", "987654321000001", "Player2", "NA"),
    ("111222333", "111222333000001", "Player3", "NA"),
    ("444555666", "444555666000001", "Player4", "NA"),
    ("777888999", "777888999000001", "Player5", "NA"),
    ("000111222", "000111222000001", "Player6", "NA"),
    ("333444555", "333444555000001", "Player7", "NA"),
    ("666777888", "666777888000001", "Player8", "NA"),
    ("999000111", "999000111000001", "Player9", "NA"),
    ("222333444", "222333444000001", "Player10", "NA"),
]

for discord_id, uid, ign, region in test_players:
    register_player(discord_id, uid, ign, region)
    print(f"Registered: {ign}")
    player = get_player(discord_id)
    print(player)

# Test 3: Store match
print("\n=== Store Match ===")
match = {
    "map": "Hacienda",
    "team_a_players": ["123456789", "987654321", "111222333", "444555666", "777888999"],
    "team_b_players": ["000111222", "333444555", "666777888", "999000111", "222333444"],
    "winner": "team_a",
    "mvp": "123456789",
    "final_score": "250-180",
    "stats": [
        {"player_id": "123456789", "kills": 30, "deaths": 12, "damage": 4500, "hill_time": 120, "mmr_change": 15},
        {"player_id": "987654321", "kills": 22, "deaths": 15, "damage": 3200, "hill_time": 90, "mmr_change": 12},
        {"player_id": "111222333", "kills": 18, "deaths": 18, "damage": 2800, "hill_time": 60, "mmr_change": 10},
        {"player_id": "444555666", "kills": 20, "deaths": 16, "damage": 3000, "hill_time": 75, "mmr_change": 11},
        {"player_id": "777888999", "kills": 15, "deaths": 20, "damage": 2400, "hill_time": 45, "mmr_change": 8},
        {"player_id": "000111222", "kills": 25, "deaths": 18, "damage": 3800, "hill_time": 100, "mmr_change": -8},
        {"player_id": "333444555", "kills": 19, "deaths": 19, "damage": 2900, "hill_time": 55, "mmr_change": -10},
        {"player_id": "666777888", "kills": 14, "deaths": 22, "damage": 2100, "hill_time": 40, "mmr_change": -12},
        {"player_id": "999000111", "kills": 17, "deaths": 17, "damage": 2600, "hill_time": 50, "mmr_change": -11},
        {"player_id": "222333444", "kills": 12, "deaths": 24, "damage": 1800, "hill_time": 30, "mmr_change": -15},
    ]
}
match_id = store_match(match)
print(f"Match ID: {match_id}")

# Test 4: Stats
print("\n=== Player Stats ===")
stats = get_player_stats("123456789")
print(stats)

# Test 5: Leaderboard
print("\n=== Leaderboard ===")
lb = get_leaderboard()
print(lb)

print("\n=== ALL TESTS COMPLETE ===")