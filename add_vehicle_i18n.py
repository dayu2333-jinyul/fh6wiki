#!/usr/bin/env python3
"""Add vehicle detail page UI translation keys to all 8 lang files."""
import json, os

BASE = "/Users/jin/Desktop/sites/内容站/fh6wiki/lang"

# Keys to add: key -> {lang: translation}
NEW_KEYS = {
    "vehicle_sec_specs": {
        "en": "Vehicle Specs", "zh": "车辆规格", "ja": "車両スペック", "ko": "차량 제원",
        "de": "Fahrzeugspezifikationen", "es": "Especificaciones", "fr": "Spécifications",
        "pt": "Especificações"
    },
    "vehicle_sec_pros_cons": {
        "en": "Pros & Cons", "zh": "优缺点", "ja": "長所と短所", "ko": "장단점",
        "de": "Vor- & Nachteile", "es": "Pros y Contras", "fr": "Avantages & Inconvénients",
        "pt": "Prós e Contras"
    },
    "vehicle_sec_tuning": {
        "en": "Best Tuning Setup", "zh": "最佳调校方案", "ja": "ベストチューニング設定",
        "ko": "최적 튜닝 설정", "de": "Bestes Tuning-Setup", "es": "Mejor Configuración",
        "fr": "Meilleur Réglage", "pt": "Melhor Ajuste"
    },
    "vehicle_sec_acquisition": {
        "en": "How to Get It", "zh": "获取方式", "ja": "入手方法", "ko": "획득 방법",
        "de": "Wie zu bekommen", "es": "Cómo Conseguirlo", "fr": "Comment l'obtenir",
        "pt": "Como Conseguir"
    },
    "vehicle_sec_events": {
        "en": "Best Events For This Car", "zh": "最适合此车的赛事", "ja": "この車に最適なイベント",
        "ko": "이 차에 적합한 이벤트", "de": "Beste Events für dieses Auto",
        "es": "Mejores Eventos", "fr": "Meilleurs Événements", "pt": "Melhores Eventos"
    },
    "vehicle_sec_related": {
        "en": "Related Guides", "zh": "相关指南", "ja": "関連ガイド", "ko": "관련 가이드",
        "de": "Verwandte Guides", "es": "Guías Relacionadas", "fr": "Guides Associés",
        "pt": "Guias Relacionados"
    },
    "vehicle_sec_map": {
        "en": "Map Locations Where This Car Excels", "zh": "此车擅长的地图位置",
        "ja": "この車が得意なマップ位置", "ko": "이 차가 뛰어난 맵 위치",
        "de": "Kartenorte für dieses Auto", "es": "Ubicaciones del Mapa",
        "fr": "Emplacements sur la Carte", "pt": "Localizações no Mapa"
    },
    "vehicle_sec_history": {
        "en": "Real Car History & Background", "zh": "实车历史与背景",
        "ja": "実車の歴史と背景", "ko": "실제 차량 역사 및 배경",
        "de": "Echte Fahrzeuggeschichte", "es": "Historia del Coche Real",
        "fr": "Histoire de la Vraie Voiture", "pt": "História do Carro Real"
    },
    "vehicle_sec_driving": {
        "en": "In-Depth Driving Impressions", "zh": "深度驾驶体验", "ja": "詳細な走行インプレッション",
        "ko": "심층 주행 감상", "de": "Detaillierte Fahreindrücke",
        "es": "Impresiones de Conducción", "fr": "Impressions de Conduite",
        "pt": "Impressões de Condução"
    },
    "vehicle_sec_upgrade": {
        "en": "Upgrade Path & Build Guide", "zh": "升级路线与改装指南",
        "ja": "アップグレードパスとビルドガイド", "ko": "업그레이드 경로 및 빌드 가이드",
        "de": "Upgrade-Pfad & Build-Guide", "es": "Guía de Mejoras",
        "fr": "Guide d'Amélioration", "pt": "Guia de Melhorias"
    },
    "vehicle_sec_tips": {
        "en": "Pro Driving Tips & Techniques", "zh": "专业驾驶技巧", "ja": "プロドライビングのヒント",
        "ko": "프로 주행 팁 및 기술", "de": "Profi-Fahrtipps",
        "es": "Consejos de Conducción Pro", "fr": "Conseils de Pilotage Pro",
        "pt": "Dicas de Condução Pro"
    },
    "vehicle_sec_similar": {
        "en": "Similar Cars", "zh": "相似车型", "ja": "類似車両", "ko": "유사 차량",
        "de": "Ähnliche Autos", "es": "Coches Similares", "fr": "Voitures Similaires",
        "pt": "Carros Semelhantes"
    },
    "vehicle_th_spec": {
        "en": "Spec", "zh": "规格", "ja": "スペック", "ko": "항목",
        "de": "Spezifikation", "es": "Especificación", "fr": "Spécification", "pt": "Especificação"
    },
    "vehicle_th_value": {
        "en": "Value", "zh": "数值", "ja": "値", "ko": "값",
        "de": "Wert", "es": "Valor", "fr": "Valeur", "pt": "Valor"
    },
    "vehicle_th_notes": {
        "en": "Notes", "zh": "备注", "ja": "備考", "ko": "비고",
        "de": "Notizen", "es": "Notas", "fr": "Notes", "pt": "Notas"
    },
    "vehicle_label_pros": {
        "en": "Pros", "zh": "优点", "ja": "長所", "ko": "장점",
        "de": "Vorteile", "es": "Ventajas", "fr": "Avantages", "pt": "Vantagens"
    },
    "vehicle_label_cons": {
        "en": "Cons", "zh": "缺点", "ja": "短所", "ko": "단점",
        "de": "Nachteile", "es": "Desventajas", "fr": "Inconvénients", "pt": "Desvantagens"
    },
    "vehicle_th_event": {
        "en": "Event Type", "zh": "赛事类型", "ja": "イベントタイプ", "ko": "이벤트 유형",
        "de": "Event-Typ", "es": "Tipo de Evento", "fr": "Type d'Événement",
        "pt": "Tipo de Evento"
    },
    "vehicle_th_rating": {
        "en": "Rating", "zh": "评级", "ja": "評価", "ko": "등급",
        "de": "Bewertung", "es": "Valoración", "fr": "Évaluation", "pt": "Avaliação"
    },
    "vehicle_stat_year": {
        "en": "Model Year", "zh": "年份", "ja": "年式", "ko": "연식",
        "de": "Baujahr", "es": "Año", "fr": "Année", "pt": "Ano"
    },
    "vehicle_stat_engine": {
        "en": "Engine", "zh": "引擎", "ja": "エンジン", "ko": "엔진",
        "de": "Motor", "es": "Motor", "fr": "Moteur", "pt": "Motor"
    },
    "vehicle_tuning_tires": {
        "en": "Tires & Rims", "zh": "轮胎与轮毂", "ja": "タイヤとホイール",
        "ko": "타이어 및 휠", "de": "Reifen & Felgen", "es": "Neumáticos y Llantas",
        "fr": "Pneus et Jantes", "pt": "Pneus e Aros"
    },
    "vehicle_tuning_drivetrain": {
        "en": "Drivetrain", "zh": "传动系统", "ja": "駆動系", "ko": "구동계",
        "de": "Antriebsstrang", "es": "Transmisión", "fr": "Transmission", "pt": "Transmissão"
    },
    "vehicle_tuning_suspension": {
        "en": "Suspension", "zh": "悬挂系统", "ja": "サスペンション", "ko": "서스펜션",
        "de": "Fahrwerk", "es": "Suspensión", "fr": "Suspension", "pt": "Suspensão"
    },
    "vehicle_tuning_aero": {
        "en": "Aero & Brakes", "zh": "空力与刹车", "ja": "エアロとブレーキ",
        "ko": "에어로 및 브레이크", "de": "Aero & Bremsen", "es": "Aero y Frenos",
        "fr": "Aéro & Freins", "pt": "Aero e Freios"
    },
    "vehicle_acq_autoshow": {
        "en": "Autoshow", "zh": "车展", "ja": "オートショー", "ko": "오토쇼",
        "de": "Autoshow", "es": "Autoshow", "fr": "Salon Auto", "pt": "Autoshow"
    },
    "vehicle_acq_seasonal": {
        "en": "Seasonal", "zh": "季节限定", "ja": "シーズナル", "ko": "시즌 이벤트",
        "de": "Saisonal", "es": "Temporada", "fr": "Saisonnier", "pt": "Temporada"
    },
    "vehicle_acq_wheelspin": {
        "en": "Wheelspin", "zh": "转盘抽奖", "ja": "ホイールスピン", "ko": "휠스핀",
        "de": "Glücksrad", "es": "Ruleta", "fr": "Roue de la Fortune", "pt": "Roleta"
    },
    "vehicle_footer": {
        "en": "FH6Wiki is a fan-made resource. Forza Horizon is a trademark of Microsoft. All car specs based on available information.",
        "zh": "FH6Wiki 为玩家自制资源站。Forza Horizon 为 Microsoft 商标。所有车辆规格基于已公开信息。",
        "ja": "FH6Wikiはファンメイドのリソースです。Forza HorizonはMicrosoftの商標です。車両スペックは入手可能な情報に基づいています。",
        "ko": "FH6Wiki는 팬 제작 리소스입니다. Forza Horizon은 Microsoft의 상표입니다. 모든 차량 사양은 공개된 정보를 기반으로 합니다.",
        "de": "FH6Wiki ist eine Fan-Ressource. Forza Horizon ist eine Marke von Microsoft. Alle Angaben basieren auf verfügbaren Informationen.",
        "es": "FH6Wiki es un recurso hecho por fans. Forza Horizon es una marca de Microsoft. Especificaciones basadas en información disponible.",
        "fr": "FH6Wiki est une ressource créée par des fans. Forza Horizon est une marque de Microsoft. Spécifications basées sur les informations disponibles.",
        "pt": "FH6Wiki é um recurso feito por fãs. Forza Horizon é uma marca registrada da Microsoft. Especificações baseadas em informações disponíveis."
    },
}

# Also add the missing cars_* keys to the 6 non-en/zh lang files
# (condensed for brevity in script output)
MISSING_CARS = {
    "cars_th_brand": {"de":"Marke","es":"Marca","fr":"Marque","ja":"ブランド","ko":"브랜드","pt":"Marca"},
    "cars_th_drive": {"de":"Antrieb","es":"Tracción","fr":"Transmission","ja":"駆動方式","ko":"구동방식","pt":"Tração"},
    "cars_th_power": {"de":"Leistung","es":"Potencia","fr":"Puissance","ja":"出力","ko":"출력","pt":"Potência"},
    "cars_th_weight": {"de":"Gewicht","es":"Peso","fr":"Poids","ja":"重量","ko":"중량","pt":"Peso"},
    "cars_th_speed": {"de":"Speed","es":"Velocidad","fr":"Vitesse","ja":"最高速","ko":"속도","pt":"Velocidade"},
    "cars_th_handling": {"de":"Handling","es":"Manejo","fr":"Maniabilité","ja":"ハンドリング","ko":"핸들링","pt":"Maneabilidade"},
    "cars_th_accel": {"de":"Beschl.","es":"Aceleración","fr":"Accélération","ja":"加速","ko":"가속","pt":"Aceleração"},
    "cars_th_pi": {"de":"PI","es":"PI","fr":"PI","ja":"PI","ko":"PI","pt":"PI"},
    "cars_filter_all": {"de":"Alle","es":"Todos","fr":"Tous","ja":"すべて","ko":"전체","pt":"Todos"},
    "cars_filter_class": {"de":"Klasse","es":"Clase","fr":"Classe","ja":"クラス","ko":"클래스","pt":"Classe"},
    "cars_filter_drivetrain": {"de":"Antrieb","es":"Tracción","fr":"Transmission","ja":"駆動方式","ko":"구동방식","pt":"Tração"},
    "cars_search": {"de":"Autos suchen...","es":"Buscar coches...","fr":"Rechercher...","ja":"車を検索...","ko":"차량 검색...","pt":"Buscar carros..."},
    "cars_sort_label": {"de":"Sortieren","es":"Ordenar","fr":"Trier","ja":"並び替え","ko":"정렬","pt":"Ordenar"},
    "cars_sort_pi_desc": {"de":"PI (Hoch→Niedrig)","es":"PI (Alto→Bajo)","fr":"PI (Haut→Bas)","ja":"PI (高→低)","ko":"PI (높은순)","pt":"PI (Alto→Baixo)"},
    "cars_sort_pi_asc": {"de":"PI (Niedrig→Hoch)","es":"PI (Bajo→Alto)","fr":"PI (Bas→Haut)","ja":"PI (低→高)","ko":"PI (낮은순)","pt":"PI (Baixo→Alto)"},
    "cars_sort_speed_desc": {"de":"Speed (Hoch→Niedrig)","es":"Velocidad (Alto→Bajo)","fr":"Vitesse (Haut→Bas)","ja":"最高速 (高→低)","ko":"속도 (높은순)","pt":"Velocidade (Alto→Baixo)"},
    "cars_sort_handling_desc": {"de":"Handling (Hoch→Niedrig)","es":"Manejo (Alto→Bajo)","fr":"Maniabilité (Haut→Bas)","ja":"ハンドリング (高→低)","ko":"핸들링 (높은순)","pt":"Maneabilidade (Alto→Baixo)"},
    "cars_sort_accel_desc": {"de":"Beschl. (Hoch→Niedrig)","es":"Aceleración (Alto→Bajo)","fr":"Accélération (Haut→Bas)","ja":"加速 (高→低)","ko":"가속 (높은순)","pt":"Aceleração (Alto→Baixo)"},
    "cars_sort_name_asc": {"de":"Name (A→Z)","es":"Nombre (A→Z)","fr":"Nom (A→Z)","ja":"名前 (A→Z)","ko":"이름 (가→하)","pt":"Nome (A→Z)"},
    "cars_sort_name_desc": {"de":"Name (Z→A)","es":"Nombre (Z→A)","fr":"Nom (Z→A)","ja":"名前 (Z→A)","ko":"이름 (하→가)","pt":"Nome (Z→A)"},
    "cars_sort_class_desc": {"de":"Klasse (Hoch→Niedrig)","es":"Clase (Alto→Bajo)","fr":"Classe (Haut→Bas)","ja":"クラス (高→低)","ko":"클래스 (높은순)","pt":"Classe (Alto→Baixo)"},
    "cars_sort_class_asc": {"de":"Klasse (Niedrig→Hoch)","es":"Clase (Bajo→Alto)","fr":"Classe (Bas→Haut)","ja":"クラス (低→高)","ko":"클래스 (낮은순)","pt":"Classe (Baixo→Alto)"},
    "cars_sort_power_desc": {"de":"Leistung (Hoch→Niedrig)","es":"Potencia (Alto→Bajo)","fr":"Puissance (Haut→Bas)","ja":"出力 (高→低)","ko":"출력 (높은순)","pt":"Potência (Alto→Baixo)"},
    "cars_view_table": {"de":"Tabelle","es":"Tabla","fr":"Tableau","ja":"テーブル","ko":"표","pt":"Tabela"},
    "cars_view_cards": {"de":"Karten","es":"Tarjetas","fr":"Cartes","ja":"カード","ko":"카드","pt":"Cartões"},
    "cars_empty": {"de":"Keine passenden Autos. Filter anpassen.","es":"Sin resultados. Ajusta los filtros.","fr":"Aucun résultat. Ajustez les filtres.","ja":"一致する車がありません。フィルターを調整してください。","ko":"일치하는 차량이 없습니다. 필터를 조정하세요.","pt":"Nenhum resultado. Ajuste os filtros."},
    "compare_cars_title": {"de":"FH6 Fahrzeugvergleich","es":"Comparador de Coches FH6","fr":"Comparateur de Voitures FH6","ja":"FH6車両比較ツール","ko":"FH6 차량 비교 도구","pt":"Comparador de Carros FH6"},
    "compare_cars_desc": {"de":"Wähle zwei Fahrzeuge und vergleiche Spezifikationen, Leistungsdaten und Klassen nebeneinander.","es":"Elige dos coches del catálogo FH6 y compara especificaciones y ratings.","fr":"Choisissez deux voitures et comparez leurs spécifications et performances.","ja":"FH6車両データベースから2台を選び、スペックとパフォーマンスを並べて比較。","ko":"FH6 차량 데이터베이스에서 두 대를 선택해 사양과 성능을 나란히 비교하세요.","pt":"Escolha dois carros e compare especificações e desempenho lado a lado."},
    "compare_cars_breadcrumb": {"de":"Fahrzeugvergleich","es":"Comparar Coches","fr":"Comparer","ja":"車両比較","ko":"차량 비교","pt":"Comparar Carros"},
    "compare_cars_select1": {"de":"-- Fahrzeug 1 --","es":"-- Coche 1 --","fr":"-- Voiture 1 --","ja":"-- 車両1を選択 --","ko":"-- 차량 1 선택 --","pt":"-- Carro 1 --"},
    "compare_cars_select2": {"de":"-- Fahrzeug 2 --","es":"-- Coche 2 --","fr":"-- Voiture 2 --","ja":"-- 車両2を選択 --","ko":"-- 차량 2 선택 --","pt":"-- Carro 2 --"},
    "compare_cars_howto_title": {"de":"So nutzt du dieses Tool","es":"Cómo usar esta herramienta","fr":"Comment utiliser cet outil","ja":"このツールの使い方","ko":"이 도구 사용법","pt":"Como usar esta ferramenta"},
    "compare_cars_howto_desc": {"de":"Wähle zwei Fahrzeuge aus den Dropdowns:","es":"Selecciona dos coches:","fr":"Sélectionnez deux voitures :","ja":"ドロップダウンから2台を選択すると：","ko":"드롭다운에서 두 차량을 선택하면:","pt":"Selecione dois carros:"},
    "compare_cars_howto_item1": {"de":"Spezifikationen nebeneinander","es":"Especificaciones lado a lado","fr":"Spécifications côte à côte","ja":"並列スペック比較","ko":"사양 나란히 비교","pt":"Especificações lado a lado"},
    "compare_cars_howto_item2": {"de":"Leistungsbalken","es":"Barras de rendimiento","fr":"Barres de performance","ja":"性能バー","ko":"성능 막대","pt":"Barras de desempenho"},
    "compare_cars_howto_item3": {"de":"Head-to-Head-Ergebnis","es":"Resultado del duelo","fr":"Résultat du duel","ja":"直接対決の結果","ko":"정면 대결 결과","pt":"Resultado do duelo"},
    "compare_cars_howto_footer": {"de":"Alle 60 FH6-Fahrzeuge enthalten.","es":"Los 60 coches de FH6 incluidos.","fr":"Les 60 voitures FH6 incluses.","ja":"FH6の全60車両を収録。","ko":"FH6 60개 차량 모두 포함.","pt":"Todos os 60 carros FH6 incluídos."},
    "compare_cars_popular_title": {"de":"Beliebte Vergleiche","es":"Comparaciones Populares","fr":"Comparaisons Populaires","ja":"人気の比較","ko":"인기 비교","pt":"Comparações Populares"},
    "compare_cars_empty": {"de":"Wähle oben zwei Fahrzeuge zum Vergleichen aus.","es":"Selecciona dos coches arriba para comparar.","fr":"Sélectionnez deux voitures ci-dessus pour comparer.","ja":"上記で比較する2台の車両を選択してください。","ko":"위에서 비교할 두 차량을 선택하세요.","pt":"Selecione dois carros acima para comparar."},
    "compare_cars_spec": {"de":"Spezifikationen","es":"Especificaciones","fr":"Spécifications","ja":"スペック","ko":"사양","pt":"Especificações"},
    "compare_cars_head2head": {"de":"Direktvergleich","es":"Duelo","fr":"Duel","ja":"直接対決","ko":"정면 대결","pt":"Duelo"},
    "compare_cars_perf_ratings": {"de":"Leistungsbewertung","es":"Ratings de Rendimiento","fr":"Notes de Performance","ja":"パフォーマンス評価","ko":"성능 평가","pt":"Avaliações de Desempenho"},
    "compare_cars_verdict_wins": {"de":"{name} führt in {wins} von {total} Kategorien.","es":"{name} lidera en {wins} de {total} categorías.","fr":"{name} mène dans {wins} catégories sur {total}.","ja":"{name} が {total} カテゴリー中 {wins} でリード。","ko":"{name} 이(가) {total}개 중 {wins}개 카테고리에서 앞섭니다.","pt":"{name} lidera em {wins} de {total} categorias."},
    "compare_cars_verdict_takes": {"de":"{name} gewinnt {count} Kategorien.","es":"{name} gana {count} categorías.","fr":"{name} remporte {count} catégories.","ja":"{name} が {count} カテゴリーで勝利。","ko":"{name} 이(가) {count}개 카테고리에서 승리.","pt":"{name} vence {count} categorias."},
    "compare_cars_verdict_tie": {"de":"{a} und {b} gewinnen je {wins} — Unentschieden.","es":"{a} y {b} ganan {wins} cada uno — empate.","fr":"{a} et {b} gagnent {wins} chacun — égalité.","ja":"{a} と {b} がそれぞれ {wins} で勝利 — 互角。","ko":"{a} 와 {b} 이(가) 각각 {wins}개로 동점.","pt":"{a} e {b} vencem {wins} cada — empate."},
    "compare_cars_class": {"de":"Klasse","es":"Clase","fr":"Classe","ja":"クラス","ko":"클래스","pt":"Classe"},
    "compare_cars_drivetrain": {"de":"Antrieb","es":"Tracción","fr":"Transmission","ja":"駆動方式","ko":"구동방식","pt":"Tração"},
    "compare_cars_power": {"de":"Leistung","es":"Potencia","fr":"Puissance","ja":"出力","ko":"출력","pt":"Potência"},
    "compare_cars_weight": {"de":"Gewicht","es":"Peso","fr":"Poids","ja":"重量","ko":"중량","pt":"Peso"},
    "compare_cars_engine": {"de":"Motor","es":"Motor","fr":"Moteur","ja":"エンジン","ko":"엔진","pt":"Motor"},
    "compare_cars_year": {"de":"Jahr","es":"Año","fr":"Année","ja":"年式","ko":"연식","pt":"Ano"},
    "compare_cars_speed": {"de":"Speed","es":"Velocidad","fr":"Vitesse","ja":"最高速","ko":"속도","pt":"Velocidade"},
    "compare_cars_handling": {"de":"Handling","es":"Manejo","fr":"Maniabilité","ja":"ハンドリング","ko":"핸들링","pt":"Maneabilidade"},
    "compare_cars_acceleration": {"de":"Beschleunigung","es":"Aceleración","fr":"Accélération","ja":"加速","ko":"가속","pt":"Aceleração"},
    "compare_cars_launch": {"de":"Start","es":"Salida","fr":"Départ","ja":"ローンチ","ko":"발진","pt":"Arranque"},
    "compare_cars_braking": {"de":"Bremsen","es":"Frenado","fr":"Freinage","ja":"ブレーキ","ko":"제동","pt":"Frenagem"},
    "compare_cars_offroad": {"de":"Gelände","es":"Off-Road","fr":"Tout-Terrain","ja":"オフロード","ko":"오프로드","pt":"Off-Road"},
    "compare_cars_pi": {"de":"PI","es":"PI","fr":"PI","ja":"PI","ko":"PI","pt":"PI"},
    "compare_cars_vs": {"de":"vs","es":"vs","fr":"vs","ja":"対","ko":"대","pt":"vs"},
    "compare_cars_too_close": {"de":"Zu knapp","es":"Demasiado reñido","fr":"Trop serré","ja":"互角","ko":"막상막하","pt":"Muito apertado"},
}

def main():
    for fname in sorted(os.listdir(BASE)):
        if not fname.endswith('.json'):
            continue
        lang = fname[:2]
        fpath = os.path.join(BASE, fname)
        with open(fpath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Add vehicle detail keys (for all languages)
        for key, trans in NEW_KEYS.items():
            if key not in data:
                data[key] = trans.get(lang, trans['en'])

        # Add missing cars/compare keys (for non-en, non-zh languages)
        if lang not in ('en', 'zh'):
            for key, trans in MISSING_CARS.items():
                if key not in data:
                    data[key] = trans.get(lang, trans.get('en', key))

        with open(fpath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Updated {fname}: {len(data)} keys")

if __name__ == '__main__':
    main()
