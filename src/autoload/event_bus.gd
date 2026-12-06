extends Node

signal battle_started(player_team: Array[CreatureInstance], enemy_team: Array[CreatureInstance])
signal battle_ended(player_won: bool)
signal dialogue_requested(text: String)
signal wild_encounter_requested
