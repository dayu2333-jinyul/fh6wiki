#!/usr/bin/env python3
"""Fast translation using google translate API via requests with connection reuse."""
import json, time, os, re

os.chdir(os.path.dirname(os.path.abspath(__file__)))

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

PROXY = {'http': 'http://127.0.0.1:7897', 'https': 'http://127.0.0.1:7897'}

LANG_MAP = {'zh': 'zh-CN', 'ja': 'ja', 'ko': 'ko', 'de': 'de', 'es': 'es', 'fr': 'fr', 'pt': 'pt'}

# Keys that already have translations in gen_lang.py
DONE_KEYS = {
    "nav_car_list","nav_map","nav_beginner_guide","nav_guides","nav_download",
    "nav_requirements","nav_tools","nav_faq","nav_switch_lang",
    "lang_en","lang_zh","lang_ja","lang_ko","lang_de","lang_es","lang_fr","lang_pt",
    "breadcrumb_home",
    "footer_tagline","footer_guides_heading","footer_guides_beginner","footer_guides_complete",
    "footer_guides_best_cars","footer_guides_money","footer_db_heading","footer_db_cars",
    "footer_db_map","footer_db_compare","footer_db_req","footer_explore_heading",
    "footer_explore_tools","footer_explore_download","footer_explore_faq","footer_explore_contact",
    "footer_disclaimer",
    "index_hero_badge","index_hero_title","index_hero_desc",
    "index_quick_facts","index_fact_date_label","index_fact_platforms_label",
    "index_fact_cars_label","index_fact_map_label","index_fact_map_val",
    "index_fact_editions_label","index_fact_editions_val","index_fact_dev_label",
    "index_dl_heading","index_dl_sub","index_routes_heading","index_routes_sub",
    "index_route1_title","index_route1_desc","index_route2_title","index_route2_desc",
    "index_route3_title","index_route3_desc",
    "index_news_heading","index_news_sub","index_guides_heading","index_guides_sub",
    "index_tools_heading","index_tools_sub","index_faq_heading","index_faq_sub",
    "index_community_heading","index_community_sub",
    "index_community1_title","index_community1_desc",
    "index_community2_title","index_community2_desc",
    "dl_hero_title","dl_hero_desc","dl_quick_heading","dl_xbox_heading","dl_ps5_heading",
    "dl_steam_heading","dl_pc_heading","dl_save_heading",
    "bg_hero_title","bg_hero_desc","bg_first_hour","bg_races_heading",
    "bg_credits_heading","bg_classes_heading","bg_mistakes_heading",
    "cars_hero_title","cars_hero_desc","cars_confirmed_manufacturers",
    "cars_types_heading","cars_classes_heading","cars_pass_heading",
    "map_hero_title","map_hero_desc","map_regions_heading","map_barn_heading",
    "map_size_heading","map_stunts_heading","map_collectibles_heading","map_houses_heading",
    "map_danger_heading","map_speedtrap_heading","map_speedzone_heading","map_drift_heading",
    "map_boards_heading","map_boards_desc",
    "guides_hero_title","guides_hero_desc","guides_money_heading","guides_xp_heading",
    "guides_tierlist_heading","guides_beginner_heading","guides_racetypes_heading",
    "guides_tuning_heading","guides_quick_tune_heading",
    "compare_hero_title","compare_hero_desc","compare_map_heading","compare_cars_heading",
    "compare_gameplay_heading","compare_easter_eggs_heading","compare_stunts_heading",
    "compare_quick_heading",
    "tools_hero_title","tools_hero_desc","tools_calc_heading","tools_credits_heading",
    "tools_tune_heading",
    "faq_hero_title","faq_hero_desc","faq_release_heading","faq_gamepass_heading",
    "faq_cars_heading","faq_tech_heading",
    "req_hero_title","req_hero_desc","req_pc_heading","req_console_heading",
    "req_storage_heading",
    "contact_title","contact_intro","contact_email_heading","contact_email_text",
    "contact_response","contact_contrib_heading","contact_ad_heading","contact_ad_text",
    "privacy_title","privacy_who_heading","privacy_collect_heading","privacy_cookies_heading",
    "privacy_third_heading","privacy_sharing_heading","privacy_contact_heading",
    "privacy_contact_text",
    "spec_label_os","spec_label_cpu","spec_label_gpu","spec_label_ram",
    "spec_label_storage","spec_label_directx",
    # FAQ + additions from batch 1
    "bg_breadcrumb","cars_breadcrumb","compare_breadcrumb","contact_breadcrumb",
    "dl_breadcrumb","faq_breadcrumb","guides_breadcrumb","map_breadcrumb",
    "privacy_breadcrumb","req_breadcrumb","tools_breadcrumb",
    "faq_hero_badge","faq_q1","faq_a1","faq_q2","faq_a2","faq_q3","faq_a3",
    "faq_q4","faq_a4","faq_q5","faq_a5","faq_q6","faq_a6","faq_q7","faq_a7",
    "faq_q8","faq_a8","faq_q9","faq_q10","faq_a10","faq_q11","faq_a11",
    "faq_q12","faq_q13","faq_a13","faq_q14","faq_a14","faq_q15","faq_a15",
}

def translate_text(session, text, dest, retries=3):
    """Translate using requests session with connection reuse."""
    url = "https://translate.googleapis.com/translate_a/single"
    params = {
        'client': 'gtx',
        'sl': 'en',
        'tl': dest,
        'dt': 't',
        'q': text
    }
    for attempt in range(retries):
        try:
            resp = session.get(url, params=params, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                # Extract translated text from response
                result = ''.join(part[0] for part in data[0] if part[0] is not None)
                return result
            else:
                time.sleep(1.0 * (attempt + 1))
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(2.0 * (attempt + 1))
            else:
                return None
    return None

def main():
    with open('lang/en.json', 'r', encoding='utf-8') as f:
        en = json.load(f)

    todo = [k for k in en if k not in DONE_KEYS and len(en[k]) >= 2]
    print(f"Keys to translate: {len(todo)}")

    # Create session with connection reuse
    session = requests.Session()
    session.proxies = PROXY

    all_trans = {}  # {key: {lang: text}}

    for lang_code, tl_code in LANG_MAP.items():
        print(f"\n[{lang_code}] Translating...", flush=True)
        lang_trans = {}
        failed = 0

        for i, key in enumerate(todo):
            text = en[key]
            result = translate_text(session, text, tl_code)
            if result:
                lang_trans[key] = result
            else:
                lang_trans[key] = text
                failed += 1

            if (i + 1) % 50 == 0:
                pct = (i+1)*100//len(todo)
                print(f"  [{lang_code}] {i+1}/{len(todo)} ({pct}%) fail={failed}", flush=True)

            time.sleep(0.15)  # minimal delay

        print(f"  [{lang_code}] Done: {len(lang_trans)} strings, {failed} failed", flush=True)
        all_trans[lang_code] = lang_trans

    with open('api_translations.json', 'w', encoding='utf-8') as f:
        json.dump(all_trans, f, ensure_ascii=False, indent=2)

    print(f"\nSaved api_translations.json")

if __name__ == '__main__':
    main()
