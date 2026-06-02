"""Scan all 12 pages for untagged td/th, classify translatable vs proper noun."""
import re, json
from pathlib import Path
from html.parser import HTMLParser

BASE = Path('/Users/jin/Desktop/fh6wiki')

with open(BASE / 'lang' / 'en.json') as f:
    en = json.load(f)

# Build en value -> key lookup for already-translated strings
en_val_to_key = {}
for k, v in en.items():
    if v.strip():
        en_val_to_key.setdefault(v.strip(), []).append(k)

class Scanner(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_td = False
        self.in_th = False
        self.td_attrs = {}
        self.th_attrs = {}
        self.results = []
        self.skip_depth = 0
        
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag in ('script','style','svg','noscript'):
            self.skip_depth += 1
        elif tag == 'td':
            self.in_td = True
            self.td_attrs = d
        elif tag == 'th':
            self.in_th = True
            self.th_attrs = d
            
    def handle_endtag(self, tag):
        if tag in ('script','style','svg','noscript'):
            self.skip_depth = max(0, self.skip_depth - 1)
        elif tag == 'td':
            self.in_td = False
            self.td_attrs = {}
        elif tag == 'th':
            self.in_th = False
            self.th_attrs = {}
            
    def handle_data(self, data):
        if self.skip_depth > 0:
            return
        text = data.strip()
        if not text or len(text) < 2:
            return
        # Skip pure numbers/symbols
        if re.match(r'^[\d\s\.,;:!?@#$%^&*()\[\]{}\-=_+/|\\~`\'"✓]+$', text):
            return
            
        tag = None
        attrs = {}
        if self.in_td:
            tag = 'td'
            attrs = self.td_attrs
        elif self.in_th:
            tag = 'th'
            attrs = self.th_attrs
            
        if tag and 'data-i18n' not in attrs:
            self.results.append((tag, text))

def is_translatable(text):
    """Check if text is a common word/phrase that should be translated."""
    # Proper nouns / data that should NOT be translated
    # Car brands
    car_brands = ['Audi','Subaru','Ferrari','Porsche','Lamborghini','BMW','Ford','Chevrolet',
                  'Nissan','Toyota','McLaren','Koenigsegg','Bugatti','Rimac','Jaguar','Porsche']
    # Car models (partial matches)
    car_models_pattern = re.compile(
        r'^(Audi|Subaru|Ferrari|Porsche|Lamborghini|BMW|Ford|Chevrolet|Nissan|Toyota|'
        r'McLaren|Koenigsegg|Bugatti|Rimac|Jaguar|Mercedes|Hennessey|Pagani|'
        r'SRT|Dodge|Jeep|Ram)\s', re.IGNORECASE)
    
    # Numbers with units
    if re.match(r'^[\d~,]+\s*(mph|m|km|sq mi|mi|min|FPS|K|M\+?|hp|cc)$', text):
        return False
    if re.match(r'^\d{4}$', text):  # Year
        return False
    if re.match(r'^[\d,\s]+$', text):  # Pure numbers
        return False
        
    # Class codes
    if text in ('S1','S2','A','B','C','D','S1 ','S2 '):
        return False
    # Drivetrain codes
    if text in ('AWD','RWD','FWD','4WD'):
        return False
    # Resolution codes
    if re.match(r'^\d+p$|^\d+K$', text):
        return False
        
    # Tech specs (with numbers)
    if re.match(r'^[\d~]+\s*(sq|mi|mph|min|GB|TB|GHz|MHz|FPS|bits)', text):
        return False
        
    # Proper game names
    if re.match(r'^(Forza Horizon [\d]+|FH[456])$', text):
        return False
        
    # Car model names (starts with brand + model)
    if car_models_pattern.match(text):
        return False
        
    # Specific known car names
    known_cars = [
        'Jesko','Chiron','P1','GT3 RS','296 GTB','Huracan',
        'Impreza 22B','Delta S4','Celica GT-Four',
        'F-150 Raptor','Bronco','Colorado ZR2',
        'Supra','Silvia S15','Trueno',
        'Mustang Dark Horse','Camaro ZL1',
        'Rimac Nevera','Taycan Turbo GT',
        '2000GT','Miura','250 GTO',
        'Goliath','Colossus','Titan',
        'SF90 Stradale','F40 Competizione','812 Superfast','Daytona SP3',
        '911 GT3 RS','918 Spyder','Cayman GT4 RS',
        'Revuelto','Huracan Tecnica','Countach LPI 800-4',
        'M4 Competition','M3 GTR','M2 Coupe','X5 M Competition','M1',
        'GT','F-150 Raptor R','Bronco Raptor','Escort RS Cosworth','Mustang Boss 302',
        'Corvette Z06','Camaro ZL1 1LE','Colorado ZR2','Chevelle SS','Bel Air',
        'GT-R Nismo','Z','Skyline GT-R V-Spec II','Silvia S15 Spec-R','240SX SE',
        'GR Supra','GR86','GR Corolla','Celica GT-Four ST205','Sprinter Trueno GT Apex',
        'P1','765LT','Artura','F1','Senna',
        'Jesko','Gemera','CCGT','Agera RS',
        'Chiron Super Sport','Divo','EB110 SS',
    ]
    for car in known_cars:
        if text == car or text.startswith(car + ' ') or text.endswith(' ' + car):
            # This is a car name reference
            return False
    
    # Console/platform names
    if re.match(r'^(Xbox|PlayStation|PS[345]|Steam|Microsoft)', text, re.IGNORECASE):
        return False
        
    # PR Stunt names (proper nouns)
    stunt_names = [
        'Coastal Cliff Jump','Volcano Launch','Rooftop Leap','Dune Blaster',
        'Forest Canopy Jump','Canyon Gap','City Rooftop Drop','Alpine Leap',
        'Coastal Highway Trap','Mountain Pass Trap','Downtown Speed Trap',
        'Desert Straight','Forest Run Trap','Festival Gate','Beachfront Radar',
        'Bridge Approach',
        'Coastal Sweep','Mountain Descent','City Circuit','Dune Twist',
        'Forest Trail','Lakeside Sprint',
        'Mountain Hairpin','Coastal Drift','Industrial Drift Zone',
        'Desert Slide','Forest Drift Trail',
    ]
    if text in stunt_names:
        return False
        
    # URLs, email
    if re.match(r'^(https?://|www\.)', text) or '@' in text:
        return False
        
    return True

pages = [
    'index.html', 'cars.html', 'map.html', 'beginner-guide.html',
    'compare.html', 'guides.html', 'contact.html', 'privacy-policy.html',
    'download.html', 'requirements.html', 'faq.html', 'tools.html'
]

all_translatable = {}

for page in pages:
    with open(BASE / page) as f:
        html = f.read()
    
    scanner = Scanner()
    scanner.feed(html)
    
    # Deduplicate and filter
    seen = set()
    translatable = []
    proper = []
    
    for tag, text in scanner.results:
        if (tag, text) in seen:
            continue
        seen.add((tag, text))
        
        if is_translatable(text):
            # Check if it already has an en.json key
            existing = en_val_to_key.get(text, [])
            translatable.append((tag, text, existing[0] if existing else None))
        else:
            proper.append((tag, text))
    
    if translatable:
        all_translatable[page] = translatable
        print(f'\n📄 {page}: {len(translatable)} translatable untagged cells + {len(proper)} proper/data')
        for tag, text, existing_key in translatable[:12]:
            flag = f'→ existing: {existing_key}' if existing_key else '→ NEED NEW KEY'
            print(f'  <{tag}>"{text[:80]}"</{tag}> {flag}')
        if len(translatable) > 12:
            print(f'  ... and {len(translatable) - 12} more')
    else:
        print(f'✅ {page}: all translatable cells tagged ({len(proper)} proper/data skipped)')

# Count totals
total_translatable = sum(len(v) for v in all_translatable.values())
needs_new = sum(1 for v in all_translatable.values() for _, _, ek in v if ek is None)
has_existing = sum(1 for v in all_translatable.values() for _, _, ek in v if ek is not None)
print(f'\n{"="*60}')
print(f'Total translatable untagged: {total_translatable}')
print(f'  Already have en.json key: {has_existing}')
print(f'  Need new key: {needs_new}')

# Output the texts that need new keys for translation
if needs_new > 0:
    print(f'\n=== Texts needing new keys ({needs_new}) ===')
    for page, items in all_translatable.items():
        for tag, text, ek in items:
            if ek is None:
                print(f'  [{page}] <{tag}>"{text}"</{tag}>')
