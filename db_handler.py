# db_handler.py
from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

# ========== PLAYER FUNCTIONS ==========

def register_player(discord_id, uid, ign, region, organization=None):
    """Register a new player. Returns True if success, False if duplicate."""
    try:
        data = {
            "discord_id": str(discord_id),
            "uid": str(uid),
            "ign": ign,
            "region": region,
            "organization": organization
        }
        response = supabase.table("players").insert(data).execute()
        return len(response.data) > 0
    except Exception as e:
        print(f"Register error: {e}")
        return False

def get_player(discord_id):
    """Get a player's full profile."""
    response = supabase.table("players").select("*").eq("discord_id", str(discord_id)).execute()
    return response.data[0] if response.data else None

def update_ign(discord_id, new_ign):
    """Update IGN while keeping all stats."""
    response = supabase.table("players").update({"ign": new_ign}).eq("discord_id", str(discord_id)).execute()
    return response.data[0] if response.data else None

# ========== MATCH FUNCTIONS ==========

def store_match(match_data):
    """
    match_data = {
        "map": "Hacienda",
        "team_a_players": ["discord_id_1", "discord_id_2", ...],
        "team_b_players": ["discord_id_6", "discord_id_7", ...],
        "winner": "team_a",
        "mvp": "discord_id_3",
        "final_score": "250-180",
        "stats": [
            {"player_id": "discord_id_1", "kills": 25, "deaths": 15, "damage": 3200, "hill_time": 85, "mmr_change": 12},
            ...
        ]
    }
    """
    try:
        # 1. Insert match
        match_insert = {
            "map": match_data["map"],
            "team_a_players": match_data["team_a_players"],
            "team_b_players": match_data["team_b_players"],
            "winner": match_data["winner"],
            "mvp": match_data.get("mvp"),
            "final_score": match_data.get("final_score")
        }
        match_result = supabase.table("matches").insert(match_insert).execute()
        match_id = match_result.data[0]["match_id"]
        
        # 2. Insert all player stats
        stats_to_insert = []
        for stat in match_data["stats"]:
            stats_to_insert.append({
                "match_id": match_id,
                "player_id": stat["player_id"],
                "kills": stat["kills"],
                "deaths": stat["deaths"],
                "damage": stat["damage"],
                "hill_time": stat["hill_time"],
                "mmr_change": stat.get("mmr_change", 0),
                "performance_rating": stat.get("performance_rating")
            })
        
        supabase.table("match_stats").insert(stats_to_insert).execute()
        
        # 3. Update player records (wins/losses, MMR, MVP count)
        _update_player_records(match_data)
        
        return match_id
        
    except Exception as e:
        print(f"Store match error: {e}")
        return None

def _update_player_records(match_data):
    """Update player stats after a match."""
    winner_team = match_data["team_a_players"] if match_data["winner"] == "team_a" else match_data["team_b_players"]
    loser_team = match_data["team_b_players"] if match_data["winner"] == "team_a" else match_data["team_a_players"]
    
    # Update winners
    for pid in winner_team:
        player = get_player(pid)
        if player:
            new_wins = player["wins"] + 1
            new_mmr = player["mmr"] + next((s["mmr_change"] for s in match_data["stats"] if s["player_id"] == pid), 0)
            new_mvp = player["mvp_count"] + (1 if pid == match_data.get("mvp") else 0)
            new_peak = max(player["peak_mmr"], new_mmr)
            
            supabase.table("players").update({
                "wins": new_wins,
                "mmr": new_mmr,
                "mvp_count": new_mvp,
                "peak_mmr": new_peak
            }).eq("discord_id", pid).execute()
    
    # Update losers
    for pid in loser_team:
        player = get_player(pid)
        if player:
            new_losses = player["losses"] + 1
            new_mmr = player["mmr"] + next((s["mmr_change"] for s in match_data["stats"] if s["player_id"] == pid), 0)
            
            supabase.table("players").update({
                "losses": new_losses,
                "mmr": new_mmr
            }).eq("discord_id", pid).execute()

# ========== QUERY FUNCTIONS (For /stats, /leaderboard) ==========

def get_player_stats(discord_id):
    """Get full career stats for a player."""
    player = get_player(discord_id)
    if not player:
        return None
    
    total_matches = player["wins"] + player["losses"]
    win_rate = round((player["wins"] / total_matches * 100), 1) if total_matches > 0 else 0
    
    # Get average stats from last 10 matches
    recent = supabase.table("match_stats").select("*").eq("player_id", str(discord_id)).order("id", desc=True).limit(10).execute()
    
    avg_kills = round(sum(m["kills"] for m in recent.data) / len(recent.data), 1) if recent.data else 0
    avg_deaths = round(sum(m["deaths"] for m in recent.data) / len(recent.data), 1) if recent.data else 0
    avg_damage = round(sum(m["damage"] for m in recent.data) / len(recent.data), 1) if recent.data else 0
    avg_hill = round(sum(m["hill_time"] for m in recent.data) / len(recent.data), 1) if recent.data else 0
    
    return {
        "ign": player["ign"],
        "rank": player["rank"],
        "mmr": player["mmr"],
        "peak_mmr": player["peak_mmr"],
        "total_matches": total_matches,
        "wins": player["wins"],
        "losses": player["losses"],
        "win_rate": win_rate,
        "mvp_count": player["mvp_count"],
        "avg_kills": avg_kills,
        "avg_deaths": avg_deaths,
        "avg_kd": round(avg_kills / avg_deaths, 2) if avg_deaths > 0 else 0,
        "avg_damage": avg_damage,
        "avg_hill_time": avg_hill,
        "reputation": player["reputation"]
    }

def get_leaderboard(limit=10):
    """Get top players by MMR."""
    response = supabase.table("players").select("ign, mmr, rank, wins, losses, mvp_count").order("mmr", desc=True).limit(limit).execute()
    return response.data

def get_recent_form(discord_id, count=10):
    """Get last N matches for a player."""
    response = supabase.table("match_stats").select("*, matches(map, final_score)").eq("player_id", str(discord_id)).order("id", desc=True).limit(count).execute()
    return response.data