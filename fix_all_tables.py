#!/usr/bin/env python3
"""
Comprehensive fix for 149 untagged translatable table cells across 6 pages.
Step 1: Generate key names and add to en.json
Step 2: Add data-i18n attributes to HTML files
"""

import json
import re
import os

BASE = '/Users/jin/Desktop/fh6wiki'

# All 149 texts that need keys, mapped to their key names
# Format: (page_file, css_selector_context, old_html, new_key)
# We'll also record the raw text for en.json

KEYS_MAP = {
    # === cars.html (21) ===
    # Car Types table - Type column
    "cars_type_hypercars": "Hypercars",
    "cars_type_supercars": "Supercars",
    "cars_type_rally": "Rally Cars",
    "cars_type_offroad": "Off-Road Trucks",
    "cars_type_drift": "Drift Cars",
    "cars_type_muscle": "Muscle Cars",
    "cars_type_electric": "Electric Cars",
    "cars_type_retro": "Retro Classics",
    # Car Types table - Best For column
    "cars_type_hypercars_best": "S2 Road Racing, Speed Traps",
    "cars_type_supercars_best": "S1 Road Racing, Speed Zones",
    "cars_type_rally_best": "Dirt Racing, Trailblazer",
    "cars_type_offroad_best": "Cross Country, Danger Signs",
    "cars_type_muscle_best": "A Class Street Scene, Drag",
    "cars_type_electric_best": "Drag Racing, Launch",
    "cars_type_retro_best": "B/C Class, Collection",
    # Car Classes table - Examples column
    "cars_class_s2_examples": "Hypercars, track-focused supercars",
    "cars_class_s1_examples": "Supercars, high-end sports cars",
    "cars_class_a_examples": "Sports cars, hot hatches",
    "cars_class_b_examples": "Classic sports, rally cars",
    "cars_class_c_examples": "Vintage, off-road, retro",
    "cars_class_d_examples": "Budget, classic, utility",

    # === beginner-guide.html (4) ===
    "bg_credits_wheelspin": "Wheelspin Flipping",
    "bg_credits_auction": "Auction House Trading",
    "bg_credits_seasonal": "Seasonal Events",
    "bg_credits_story": "Story Missions",

    # === compare.html (52) ===
    "compare_evs_launch": "~10 EVs at launch",
    "compare_car_pass_label": "Car Pass",
    "compare_car_pass_fh5": "34 cars (1/week)",
    "compare_car_pass_fh6": "42 cars (1/week)",
    "compare_barn_finds_val": "5 rumored (250 GTO, XJ220, 959, 2000GT, Miura)",
    "compare_new_to_forza": "New-to-Forza",
    "compare_stunts_th_type": "Stunt Type",
    "compare_stunts_th_fh6_count": "FH6 Count",
    "compare_stunts_th_fh5_count": "FH5 Count",
    "compare_stunts_th_hardest": "FH6 Hardest 3★",
    "compare_stunts_danger_signs": "Danger Signs",
    "compare_stunts_danger_hardest": "Volcano Launch — 500m",
    "compare_stunts_speed_traps": "Speed Traps",
    "compare_stunts_speed_hardest": "Desert Straight — 250 mph",
    "compare_stunts_speed_zones": "Speed Zones",
    "compare_stunts_speedzone_hardest": "Coastal Sweep — 150 mph avg",
    "compare_stunts_drift_zones": "Drift Zones",
    "compare_stunts_drift_hardest": "Mountain Hairpin — 120,000 pts",
    "compare_stunts_trailblazer": "Trailblazer",
    "compare_stunts_trailblazer_hardest": "Jungle Rush — 45 sec",
    "compare_map_size_label": "Map size",
    "compare_map_size_fh6": "FH6 +42%",
    "compare_map_size_fh5": "FH5 (baseline)",
    "compare_road_network_label": "Road network",
    "compare_road_network_fh6": "FH6 +35%",
    "compare_road_network_fh5": "FH5 (baseline)",
    "compare_region_count_label": "Region count",
    "compare_region_count_fh6": "6 distinct",
    "compare_region_count_fh5": "11 biomes",
    "compare_biomes_fh5": "FH5 more biomes",
    "compare_car_count_label": "Car count (launch)",
    "compare_car_count_fh5": "FH5 (more at launch)",
    "compare_car_count_fh6": "FH6 (500+)",
    "compare_seasons_label": "Seasons",
    "compare_seasons_fh6": "Regional dynamic",
    "compare_seasons_fh5": "None (static)",
    "compare_city_density_label": "City density",
    "compare_city_density_fh6": "True urban grid",
    "compare_city_density_fh5": "Small town only",
    "compare_player_houses_label": "Player houses",
    "compare_player_houses_fh6": "6 with unique perks",
    "compare_player_houses_fh5": "7 with unique perks",
    "compare_fast_travel_fh6": "FH6 (less density)",
    "compare_fast_travel_fh5": "Comparable",
    "compare_xp_boards_label": "XP boards",
    "compare_xp_boards_fh6": "FH6 (fewer, bigger)",
    "compare_xp_boards_fh5": "FH5 (more to find)",
    "compare_ft_boards_label": "Fast travel boards",
    "compare_ft_boards_val": "Equal",
    "compare_pr_stunts_label": "PR stunts",
    "compare_pr_stunts_fh6": "FH6 (more variety)",
    "compare_pr_stunts_fh5": "FH5 (more volume)",
    "compare_barn_finds_label": "Barn finds",
    "compare_barn_finds_fh6": "FH6 (new classics)",
    "compare_car_pass_size_label": "Car Pass size",
    "compare_car_pass_size_fh6": "42 cars",
    "compare_car_pass_size_fh5": "34 cars",
    "compare_online_arcade_label": "Online Arcade",
    "compare_online_arcade_fh6": "Every 15 min",
    "compare_online_arcade_fh5": "Every 30 min",
    "compare_tuning_depth_label": "Tuning depth",
    "compare_tuning_depth_fh6": "Per-gear + presets",
    "compare_tuning_depth_fh5": "Standard",

    # === guides.html (62) ===
    # Credit farming methods
    "guides_method_goliath": "The Marathon",
    "guides_method_goliath_type": "EventLab Blueprints",
    "guides_method_goliath_creator": "User Created",
    "guides_method_goliath_time": "0.5–5 min",
    "guides_method_goliath_cr": "1M–20M",
    "guides_method_goliath_why": "Long race = big XP dump at finish",
    "guides_method_arcade": "Horizon Arcade",
    "guides_method_arcade_type": "Forzathon",
    "guides_method_arcade_creator": "Auto-match",
    "guides_method_arcade_time": "5–10 min",
    "guides_method_arcade_cr": "50K–150K",
    "guides_method_arcade_why": "Co-op — you cannot lose",
    "guides_method_story": "Story Missions",
    "guides_method_story_type": "Single Player",
    "guides_method_story_creator": "Dev Created",
    "guides_method_story_time": "10–20 min",
    "guides_method_story_cr": "100K–300K",
    "guides_method_story_why": "One-time but very efficient",
    "guides_method_danger": "Danger Signs (3★)",
    "guides_method_danger_type": "PR Stunt",
    "guides_method_danger_creator": "Dev Created",
    "guides_method_danger_time": "1–3 min",
    "guides_method_danger_cr": "15K–30K",
    "guides_method_danger_why": "Fast, repeatable for mastery",
    # Best cars table headers
    "guides_cars_th_strength": "Strength",
    # S2 class cars
    "guides_s2_koenigsegg": "Koenigsegg Jesko",
    "guides_s2_koenigsegg_desc": "Top speed, all-around best",
    "guides_s2_amg_one": "Mercedes-AMG ONE",
    "guides_s2_amg_one_desc": "Handling, technical tracks",
    "guides_s2_rimac": "Rimac Nevera",
    "guides_s2_rimac_desc": "Launch, AWD instant torque",
    # S1 class cars
    "guides_s1_mosler": "Mosler MT900S",
    "guides_s1_mosler_desc": "Budget S2 pick",
    "guides_s1_ferrari": "Ferrari 488 Pista",
    "guides_s1_ferrari_desc": "Best road handling",
    "guides_s1_huracan": "Lamborghini Huracán",
    "guides_s1_huracan_desc": "Excellent mixed circuits",
    "guides_s1_918": "Porsche 918 Spyder",
    "guides_s1_918_desc": "AWD traction, great in rain",
    # A class cars
    "guides_a_viper": "Dodge Viper ACR",
    "guides_a_viper_desc": "Best top speed on straights",
    "guides_a_cayman": "Porsche Cayman GT4",
    "guides_a_cayman_desc": "Agility, tight cornering",
    "guides_a_jeep": "Jeep Trailcat",
    "guides_a_jeep_desc": "Off-road S1 king",
    "guides_a_subaru": "Subaru WRX STI",
    "guides_a_subaru_desc": "All-weather AWD",
    # B class cars
    "guides_b_civic": "Honda Civic Type R",
    "guides_b_civic_desc": "Urban circuits, hot hatch",
    "guides_b_silvia": "Nissan Silvia S15",
    "guides_b_silvia_desc": "Drift, style, fun",
    "guides_b_bronco": "Ford Bronco",
    "guides_b_bronco_desc": "Best A class off-road truck",
    # C/D class cars
    "guides_c_rx7": "Mazda RX-7 Spirit R",
    "guides_c_rx7_desc": "Lightweight cornering",
    "guides_c_lancia": "Lancia Delta Integrale",
    "guides_c_lancia_desc": "Rally A class legend",
    "guides_d_escort": "Ford Escort RS Turbo",
    "guides_d_escort_desc": "B class dirt king",
    "guides_d_audi": "Audi Sport Quattro",
    "guides_d_audi_desc": "Group B icon, very stable",
    "guides_d_mini": "Mini Cooper S",
    "guides_d_mini_desc": "Vintage road, competitive",
    # Tuning reference table
    "guides_tune_tire_pressure_fr": "Tire Pressure (F / R)",
    "guides_tune_final_drive": "Final Drive",
    "guides_tune_camber_front": "Camber Front",
    "guides_tune_camber_rear": "Camber Rear",
    "guides_tune_arb_front": "ARB Front",
    "guides_tune_arb_rear": "ARB Rear",
    "guides_tune_springs_front": "Springs Front",
    "guides_tune_springs_rear": "Springs Rear",
    "guides_tune_ride_height": "Ride Height",
    "guides_tune_accel_lock": "Accel Lock",
    "guides_tune_brake_balance": "Brake Balance",

    # === download.html (6) ===
    "dl_store_ps": "PS Store",
    "dl_not_on_ps": "Not on PS",
    "dl_pc_steam": "PC — Steam",
    "dl_pc_gamepass": "PC — Game Pass",
    "dl_na": "N/A",
    "dl_pc_msstore": "PC — MS Store",

    # === requirements.html (4) ===
    "req_features_xbox_x": "Ray tracing, VRR, Quick Resume",
    "req_features_xbox_s": "VRR, Quick Resume",
    "req_features_ps5": "Ray tracing, VRR, DualSense haptics",
    "req_features_ps5_pro": "Enhanced ray tracing, PSSR upscaling",
}

# Load existing en.json
with open(f'{BASE}/lang/en.json', 'r', encoding='utf-8') as f:
    en = json.load(f)

print(f"Existing keys: {len(en)}")

# Add new keys
new_count = 0
for key, value in KEYS_MAP.items():
    if key not in en:
        en[key] = value
        new_count += 1
    else:
        print(f"  SKIP (already exists): {key}")

print(f"New keys added: {new_count}")
print(f"Total keys: {len(en)}")

# Write updated en.json
with open(f'{BASE}/lang/en.json', 'w', encoding='utf-8') as f:
    json.dump(en, f, ensure_ascii=False, indent=2)
    f.write('\n')

print("en.json updated ✓")

# Save keys list for translation script
with open('/tmp/new_keys.json', 'w', encoding='utf-8') as f:
    json.dump(KEYS_MAP, f, ensure_ascii=False, indent=2)

print(f"\nSaved {len(KEYS_MAP)} key mappings to /tmp/new_keys.json")
print("Done! Next: translate to 7 languages, then tag HTML.")
