#!/usr/bin/env python3
"""
Batch generator for 66 extra pages: brand overviews, class tier lists, race type guides,
barn finds, house guides, vehicle comparisons, tech guides.
Facts: standalone script, no callers, generates HTML consumed via sitemap/internal links.
"""
import os, random, html
random.seed(42)

BASE = os.path.dirname(os.path.abspath(__file__))

# ── helpers ──────────────────────────────────────────────────────
def head(title, desc="", schema_type="Article"):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="{html.escape(desc)}">
<title>{html.escape(title)} | FH6 Wiki</title>
<link rel="icon" type="image/svg+xml" href="/images/favicon.svg">
<link rel="stylesheet" href="/css/style.css">
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"{schema_type}","headline":"{html.escape(title)}","description":"{html.escape(desc)}","datePublished":"2026-05-23","author":{{"@type":"Organization","name":"FH6 Wiki"}}}}
</script>
<meta property="og:title" content="{html.escape(title)} | FH6 Wiki">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="FH6 Wiki">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)} | FH6 Wiki">
<meta name="twitter:description" content="{html.escape(desc)}">
<script defer src="../js/cookie-consent.js"></script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-3FCJB1YWCD"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-3FCJB1YWCD');</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1316615621382189" crossorigin="anonymous"></script>
</head>
<body>
<nav>
<a href="/" class="logo">FH6<span>Wiki</span></a>
<a href="/cars.html">Car List</a>
<a href="/map.html">Map</a>
<a href="/guides/barn-finds.html">Barn Finds</a>
<a href="/guides/houses.html">Houses</a>
<a href="/guides/tuning-guide-basics.html">Tuning</a>
</nav>
<main>'''

def footer():
    return '''</main>
<footer><p>&copy; 2026 FH6 Wiki. Not affiliated with Microsoft or Playground Games.</p>
<p style="margin-top:8px;font-size:13px"><a href="../privacy-policy">Privacy Policy</a> | <a href="../terms-of-service">Terms of Service</a></p>
</footer>
</body>
</html>'''

def wrap(title, desc, body, schema="Article"):
    return head(title, desc, schema) + body + footer()

# ── phrase pools ─────────────────────────────────────────────────
OPENERS = [
    "When it comes to", "If you're wondering about", "Let's talk about",
    "Here's the deal with", "Looking at", "Diving into", "Time to break down",
    "One thing a lot of players ask about is", "It's worth covering",
    "Pretty much every FH6 player will eventually ask about",
]
TRANSITIONS = [
    "Now,", "Here's the thing:", "What you need to know:", "The short version:",
    "Bottom line:", "Honestly,", "To be real with you,", "To put it simply:",
]
CLOSERS = [
    "That's the rundown.", "That covers the essentials.", "Hopefully that clears things up.",
    "That should give you a solid starting point.", "That's the gist of it.",
    "That's about everything you need to know.", "Should be enough to get you going.",
]
PROS_PHRASES = ["handles like a dream", "acceleration is brutal", "top speed is wild",
    "corners are where it shines", "feels planted at high speed", "launch is ridiculous",
    "braking is top-tier", "responsive steering", "lightweight chassis", "balanced aero"]
CONS_PHRASES = ["can be twitchy under braking", "a bit tail-happy", "takes practice to master",
    "not the best for tight corners", "mid-range could be better", "stock tires struggle",
    "heavy in the corners", "needs tuning to really shine", "aero wash affects stability"]
TUNING_PHRASES = ["drop tire pressure 2-3 PSI", "stiffen front anti-roll bar",
    "soften rear springs slightly", "add a touch of negative camber",
    "bump rebound stiffness up", "adjust final drive ratio", "widen rear track a bit",
    "increase downforce on rear wing", "reduce front ride height slightly",
    "add differential lock on deceleration"]
TIP_PHRASES = ["don't sleep on the tuning menu", "try different tire compounds",
    "practice your launch timing", "watch the racing line indicator",
    "feather the throttle out of slow corners", "use manual shifting for better control",
    "trail-braking works wonders here", "know when to short-shift",
    "take time to learn the track layout", "upgrade handling before power"]

# ── write helper ─────────────────────────────────────────────────
def write_page(filepath, content):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

# ══════════════════════════════════════════════════════════════════
# DATA
# ══════════════════════════════════════════════════════════════════

BRANDS = [
    {"name":"Acura","slug":"acura","country":"Japan","founded":1986,"blurb":"Honda's luxury and performance arm, known for the NSX and Type S models.","cars":[{"name":"NSX","slug":"acura-nsx","year":2017,"class":"S1","pi":870}]},
    {"name":"Aston Martin","slug":"astonmartin","country":"UK","founded":1913,"blurb":"British grand touring and luxury sports cars with unmistakable styling.","cars":[{"name":"Valhalla","slug":"astonmartin-valhalla","year":2025,"class":"S1","pi":905},{"name":"Valkyrie","slug":"astonmartin-valkyrie","year":2023,"class":"S2","pi":960}]},
    {"name":"BMW","slug":"bmw","country":"Germany","founded":1916,"blurb":"Ultimate Driving Machine — precision engineering from Munich.","cars":[{"name":"M5 CS","slug":"bmw-m5-cs","year":2022,"class":"A","pi":800},{"name":"M4 Competition","slug":"bmw-m4-competition","year":2023,"class":"A","pi":790}]},
    {"name":"Bugatti","slug":"bugatti","country":"France","founded":1909,"blurb":"Hypercars that push the absolute limits of speed and engineering.","cars":[{"name":"Chiron Super Sport","slug":"bugatti-chiron-super-sport","year":2022,"class":"S2","pi":945},{"name":"Bolide","slug":"bugatti-bolide","year":2024,"class":"S2","pi":980}]},
    {"name":"Chevrolet","slug":"chevrolet","country":"USA","founded":1911,"blurb":"America's heartland brand, from Corvettes to COPO Camaros.","cars":[{"name":"Corvette Z06","slug":"chevrolet-corvette-z06","year":2023,"class":"S1","pi":850},{"name":"Camaro ZL1","slug":"chevrolet-camaro-zl1","year":2022,"class":"A","pi":810}]},
    {"name":"Dodge","slug":"dodge","country":"USA","founded":1900,"blurb":"Raw American muscle with ridiculous horsepower numbers.","cars":[{"name":"Challenger SRT Demon","slug":"dodge-challenger-srt-demon","year":2023,"class":"S1","pi":840}]},
    {"name":"Ferrari","slug":"ferrari","country":"Italy","founded":1939,"blurb":"The prancing horse — racing heritage meets Italian passion.","cars":[{"name":"SF90 Stradale","slug":"ferrari-sf90-stradale","year":2022,"class":"S1","pi":900},{"name":"FXX-K Evo","slug":"ferrari-fxx-k-evo","year":2020,"class":"S2","pi":950},{"name":"LaFerrari","slug":"ferrari-laferrari","year":2015,"class":"S1","pi":930}]},
    {"name":"Ford","slug":"ford","country":"USA","founded":1903,"blurb":"From Mustangs to GTs, Ford brings American performance to every class.","cars":[{"name":"Mustang Dark Horse","slug":"ford-mustang-dark-horse","year":2024,"class":"A","pi":805},{"name":"GT","slug":"ford-gt","year":2020,"class":"S1","pi":910}]},
    {"name":"Hennessey","slug":"hennessey","country":"USA","founded":1991,"blurb":"Texas-based tuner turned hypercar manufacturer — pure speed obsession.","cars":[{"name":"Venom F5","slug":"hennessey-venom-f5","year":2023,"class":"S2","pi":975}]},
    {"name":"Honda","slug":"honda","country":"Japan","founded":1948,"blurb":"VTEC legends and Type R icons — accessible performance perfected.","cars":[{"name":"Civic Type R","slug":"honda-civic-type-r","year":2023,"class":"A","pi":780}]},
    {"name":"Jaguar","slug":"jaguar","country":"UK","founded":1922,"blurb":"British elegance meets predatory performance.","cars":[{"name":"F-Type R","slug":"jaguar-f-type-r","year":2023,"class":"A","pi":795}]},
    {"name":"Koenigsegg","slug":"koenigsegg","country":"Sweden","founded":1994,"blurb":"Swedish hypercar madness — record-breaking speed and innovation.","cars":[{"name":"Jesko","slug":"koenigsegg-jesko","year":2023,"class":"S2","pi":985},{"name":"Gemera","slug":"koenigsegg-gemera","year":2024,"class":"S1","pi":920}]},
    {"name":"Lamborghini","slug":"lamborghini","country":"Italy","founded":1963,"blurb":"Raging bulls from Sant'Agata — dramatic, loud, and unforgettable.","cars":[{"name":"Revuelto","slug":"lamborghini-revuelto","year":2024,"class":"S1","pi":915},{"name":"Huracan STO","slug":"lamborghini-huracan-sto","year":2021,"class":"S1","pi":880}]},
    {"name":"Lotus","slug":"lotus","country":"UK","founded":1948,"blurb":"Simplify, then add lightness — Colin Chapman's philosophy lives on.","cars":[{"name":"Emira","slug":"lotus-emira","year":2023,"class":"A","pi":785}]},
    {"name":"Mazda","slug":"mazda","country":"Japan","founded":1920,"blurb":"Rotary engines and MX-5 magic — driving joy above all else.","cars":[{"name":"MX-5 Miata","slug":"mazda-mx-5-miata","year":2023,"class":"B","pi":650}]},
    {"name":"McLaren","slug":"mclaren","country":"UK","founded":1963,"blurb":"Formula 1 DNA in every car — relentless pursuit of aerodynamic perfection.","cars":[{"name":"P1","slug":"mclaren-p1","year":2014,"class":"S2","pi":940},{"name":"F1","slug":"mclaren-f1","year":1995,"class":"S1","pi":920}]},
    {"name":"Mercedes","slug":"mercedes","country":"Germany","founded":1926,"blurb":"German engineering excellence from AMG GT to the legendary Silver Arrows.","cars":[{"name":"AMG GT Black Series","slug":"mercedes-amg-gt-black-series","year":2021,"class":"S1","pi":875}]},
    {"name":"Mitsubishi","slug":"mitsubishi","country":"Japan","founded":1917,"blurb":"Rally-bred legends — Lancer Evolution and all-wheel-drive mastery.","cars":[{"name":"Lancer Evo X","slug":"mitsubishi-lancer-evo-x","year":2015,"class":"B","pi":720}]},
    {"name":"Nissan","slug":"nissan","country":"Japan","founded":1933,"blurb":"Godzilla and friends — Nissan's GT-R legacy and Z heritage.","cars":[{"name":"GT-R Nismo","slug":"nissan-gt-r-nismo","year":2024,"class":"S1","pi":890},{"name":"Z","slug":"nissan-z","year":2023,"class":"A","pi":770}]},
    {"name":"Pagani","slug":"pagani","country":"Italy","founded":1992,"blurb":"Automotive art — handcrafted hypercars with bespoke AMG V12 engines.","cars":[{"name":"Huayra BC","slug":"pagani-huayra-bc","year":2020,"class":"S2","pi":935}]},
    {"name":"Porsche","slug":"porsche","country":"Germany","founded":1931,"blurb":"Engineering purity from Stuttgart — 911, from legend to modern icon.","cars":[{"name":"911 GT3 RS","slug":"porsche-911-gt3-rs","year":2023,"class":"S1","pi":895},{"name":"918 Spyder","slug":"porsche-918-spyder","year":2015,"class":"S2","pi":955}]},
    {"name":"Rimac","slug":"rimac","country":"Croatia","founded":2009,"blurb":"Electric hypercar pioneer — redefining what performance means.","cars":[{"name":"Nevera","slug":"rimac-nevera","year":2023,"class":"S2","pi":990}]},
    {"name":"Subaru","slug":"subaru","country":"Japan","founded":1953,"blurb":"Boxer engines and symmetrical AWD — rally heritage runs deep.","cars":[{"name":"WRX STI","slug":"subaru-wrx-sti","year":2020,"class":"B","pi":730}]},
    {"name":"Toyota","slug":"toyota","country":"Japan","founded":1937,"blurb":"From Supra to GR Corolla — Toyota's performance renaissance.","cars":[{"name":"Supra GR","slug":"toyota-supra-gr","year":2023,"class":"A","pi":775},{"name":"GR86","slug":"toyota-gr86","year":2023,"class":"B","pi":680}]},
    {"name":"Ultima","slug":"ultima","country":"UK","founded":1992,"blurb":"Track-focused brutality — lightweight chassis, massive power.","cars":[{"name":"RS","slug":"ultima-rs","year":2023,"class":"S1","pi":860}]},
    {"name":"Volkswagen","slug":"volkswagen","country":"Germany","founded":1937,"blurb":"The people's car — from Golf GTI to ID.R electric records.","cars":[{"name":"Golf R","slug":"volkswagen-golf-r","year":2024,"class":"A","pi":760}]},
]

CLASSES = [
    {"name":"S2 Class","slug":"s2-class","pi":"901-1000","desc":"The absolute peak of automotive performance. Hypercars, track-only monsters, and the fastest machines in FH6.","best_cars":["rimac-nevera","koenigsegg-jesko","bugatti-bolide","porsche-918-spyder","ferrari-fxx-k-evo"]},
    {"name":"S1 Class","slug":"s1-class","pi":"801-900","desc":"Supercar territory — these are the cars that dominate most races and set competitive lap times.","best_cars":["ferrari-sf90-stradale","lamborghini-revuelto","mclaren-f1","porsche-911-gt3-rs","ford-gt"]},
    {"name":"A Class","slug":"a-class","pi":"701-800","desc":"The sweet spot for many players — quick enough to be exciting, manageable enough to be fun.","best_cars":["bmw-m5-cs","chevrolet-camaro-zl1","ford-mustang-dark-horse","honda-civic-type-r","toyota-supra-gr"]},
    {"name":"B Class","slug":"b-class","pi":"601-700","desc":"Hot hatches, lightweight coupes, and classic sports cars — pure driving enjoyment.","best_cars":["mazda-mx-5-miata","toyota-gr86","mitsubishi-lancer-evo-x","subaru-wrx-sti"]},
    {"name":"C Class","slug":"c-class","pi":"501-600","desc":"Everyday performance cars — where technique matters more than raw speed.","best_cars":[]},
    {"name":"D Class","slug":"d-class","pi":"100-500","desc":"The starting point — vintage classics and economy cars that reward clean driving.","best_cars":[]},
]

RACE_TYPES = [
    {"name":"Road Racing","slug":"road-racing","desc":"Traditional circuit and point-to-point races on paved roads. The most common event type in FH6.","best_class":"S1","tips":["Learn the racing line for each track","Brake early, accelerate out","Use manual shifting for optimal RPM control","Tune for balanced handling and top speed"],"cars":["porsche-911-gt3-rs","ferrari-sf90-stradale","mclaren-f1"]},
    {"name":"Drag Racing","slug":"drag-racing","desc":"Pure acceleration — quarter-mile and half-mile straight-line sprints.","best_class":"S2","tips":["AWD is king for launch grip","Tune final drive for top-end pull","Perfect your launch RPM","Drag tires are a must"],"cars":["rimac-nevera","bugatti-bolide","dodge-challenger-srt-demon"]},
    {"name":"Drifting","slug":"drifting","desc":"Score points through controlled slides — style and angle matter more than speed.","best_class":"A","tips":["RWD with high horsepower","Turn off traction control","Feather the throttle to maintain angle","Use the full width of the road"],"cars":["toyota-supra-gr","nissan-z","ford-mustang-dark-horse"]},
    {"name":"Cross Country","slug":"cross-country","desc":"Off-road racing through dirt, mud, and rough terrain.","best_class":"A","tips":["Raise ride height for ground clearance","Soften suspension for rough terrain","AWD strongly recommended","Watch for water crossings"],"cars":["subaru-wrx-sti","ford-mustang-dark-horse","mitsubishi-lancer-evo-x"]},
    {"name":"Street Racing","slug":"street-racing","desc":"Underground night racing on city streets — traffic, tight corners, and high stakes.","best_class":"S1","tips":["Quick steering response is crucial","Watch for traffic as obstacles","Short gearing for rapid acceleration","Brake upgrades make a big difference"],"cars":["honda-civic-type-r","nissan-gt-r-nismo","lamborghini-huracan-sto"]},
]

BARN_FINDS = [
    {"name":"Ferrari 250 GTO","slug":"ferrari-250-gto","region":"Northwest Mexico","year":1962,"value":"$50,000,000","restore_cost":"$500,000","restore_time":"7 days","desc":"The holy grail of barn finds — one of the most valuable cars ever made, hidden in a dusty barn for decades."},
    {"name":"Jaguar E-Type","slug":"jaguar-e-type","region":"East Coast","year":1961,"value":"$350,000","restore_cost":"$85,000","restore_time":"3 days","desc":"Enzo Ferrari called it the most beautiful car ever made. This Series 1 is a time capsule."},
    {"name":"Ford Mustang Boss 302","slug":"ford-mustang-boss-302","region":"Arizona Desert","year":1969,"value":"$250,000","restore_cost":"$45,000","restore_time":"2 days","desc":"Trans-Am homologation special — high-revving V8, iconic styling, sitting in a desert garage."},
    {"name":"Porsche 356 Speedster","slug":"porsche-356-speedster","region":"Baja California","year":1957,"value":"$400,000","restore_cost":"$120,000","restore_time":"4 days","desc":"The car that started Porsche's legend — lightweight, elegant, and surprisingly fast for its era."},
    {"name":"Toyota 2000GT","slug":"toyota-2000gt","region":"Central Mexico","year":1967,"value":"$1,200,000","restore_cost":"$200,000","restore_time":"5 days","desc":"Japan's first supercar — ultra-rare, stunningly beautiful, a true collector's dream."},
]

HOUSES = [
    {"name":"Casa Bella","slug":"casa-bella","region":"Coastal Village","cost":"$250,000","bonus":"Unlocks fast travel discount","desc":"A modest beachside villa — perfect starter home with easy access to coastal roads."},
    {"name":"Castillo del Sol","slug":"castillo-del-sol","region":"Hilltop","cost":"$1,500,000","bonus":"Unlocks Barn Find hints","desc":"Mediterranean-style castle with panoramic views and a 10-car garage."},
    {"name":"La Granja","slug":"la-granja","region":"Farmland","cost":"$500,000","bonus":"Unlocks Skill Song multiplier","desc":"Converted farmhouse with workshop space — great for serious tuners."},
    {"name":"Hotel Castillo","slug":"hotel-castillo","region":"City Center","cost":"$5,000,000","bonus":"Daily wheelspin + VIP garage","desc":"Luxury penthouse at the top of the city's most exclusive hotel."},
    {"name":"El Lago Retreat","slug":"el-lago-retreat","region":"Lake District","cost":"$750,000","bonus":"Unlocks Photo Mode locations","desc":"Peaceful lakeside cabin with a private dock and mountain road access."},
    {"name":"The Hacienda","slug":"the-hacienda","region":"Desert Oasis","cost":"$3,200,000","bonus":"Max garage slots + auction fee discount","desc":"Sprawling desert estate with the largest garage in the game."},
]

COMPARISONS = [
    {"title":"Rimac Nevera vs Koenigsegg Jesko","slug":"rimac-nevera-vs-koenigsegg-jesko","cars":["rimac-nevera","koenigsegg-jesko"],"question":"Electric hypercar or twin-turbo V8?","desc":"The two fastest production cars in FH6 go head-to-head. The Nevera delivers instant torque with surgical precision while the Jesko brings raw combustion drama and a higher top speed.","verdict":"For drag racing and consistency, the Nevera wins. For pure excitement and top-end runs, the Jesko takes it."},
    {"title":"Ferrari SF90 Stradale vs Lamborghini Revuelto","slug":"ferrari-sf90-vs-lamborghini-revuelto","cars":["ferrari-sf90-stradale","lamborghini-revuelto"],"question":"Italy's finest — which hybrid V12 rages harder?","desc":"Both are plug-in hybrid V12 flagships. The SF90 is more refined and track-focused while the Revuelto is louder, wilder, and built for drama.","verdict":"SF90 for lap times, Revuelto for presence and fun factor."},
    {"title":"Porsche 911 GT3 RS vs McLaren F1","slug":"porsche-911-gt3-rs-vs-mclaren-f1","cars":["porsche-911-gt3-rs","mclaren-f1"],"question":"Modern precision vs 90s legend — which ages better?","desc":"The GT3 RS is the benchmark for modern track performance. The F1 is a 90s icon that still holds its own.","verdict":"GT3 RS for competitive racing, F1 for collecting and historical significance."},
    {"title":"Bugatti Bolide vs Hennessey Venom F5","slug":"bugatti-bolide-vs-hennessey-venom-f5","cars":["bugatti-bolide","hennessey-venom-f5"],"question":"Two hypercars built for one thing — speed.","desc":"The Bolide is Bugatti's most extreme track weapon. The Venom F5 is Hennessey's answer — lighter, simpler, and aiming for 300+ mph.","verdict":"Bolide for cornering capability, Venom F5 for straight-line insanity."},
    {"title":"BMW M5 CS vs Ford Mustang Dark Horse","slug":"bmw-m5-cs-vs-ford-mustang-dark-horse","cars":["bmw-m5-cs","ford-mustang-dark-horse"],"question":"German sedan or American muscle — best all-rounder?","desc":"The M5 CS is a four-door supercar killer. The Dark Horse is the most track-capable Mustang ever.","verdict":"M5 CS for practicality and refinement, Dark Horse for raw character and value."},
    {"title":"Nissan GT-R Nismo vs Porsche 911 GT3 RS","slug":"nissan-gt-r-nismo-vs-porsche-911-gt3-rs","cars":["nissan-gt-r-nismo","porsche-911-gt3-rs"],"question":"Godzilla vs the 911 — which track weapon rules?","desc":"Two all-wheel-drive giants with decades of rivalry. The GT-R brings brutal force, the GT3 RS brings surgical precision.","verdict":"GT-R Nismo for AWD stability in mixed conditions, GT3 RS for pure track dominance."},
    {"title":"McLaren P1 vs Ferrari LaFerrari","slug":"mclaren-p1-vs-ferrari-laferrari","cars":["mclaren-p1","ferrari-laferrari"],"question":"Hypercar Holy Trinity rematch — which hybrid icon wins?","desc":"The P1 and LaFerrari defined the hybrid hypercar era. Both pack Formula 1 tech in road-legal bodies.","verdict":"P1 for track performance and tech, LaFerrari for emotional driving experience."},
    {"title":"Honda Civic Type R vs Toyota Supra GR","slug":"honda-civic-type-r-vs-toyota-supra-gr","cars":["honda-civic-type-r","toyota-supra-gr"],"question":"Japanese performance — FWD precision vs RWD power.","desc":"The Civic Type R is the king of front-wheel-drive performance. The Supra GR brings rear-drive turbocharged fun.","verdict":"Civic Type R for practicality and cornering precision, Supra GR for drifting and tuning potential."},
    {"title":"Pagani Huayra BC vs Aston Martin Valkyrie","slug":"pagani-huayra-bc-vs-astonmartin-valkyrie","cars":["pagani-huayra-bc","astonmartin-valkyrie"],"question":"Art or science — which hypercar philosophy wins?","desc":"The Huayra BC is handcrafted automotive art. The Valkyrie is an F1 car with license plates.","verdict":"Huayra BC for style and exclusivity, Valkyrie for no-compromise track performance."},
    {"title":"AWD vs RWD — Which Drivetrain for Racing?","slug":"awd-vs-rwd-drag-racing","cars":["rimac-nevera","dodge-challenger-srt-demon"],"question":"For FH6 racing, should you go AWD or RWD?","desc":"AWD gives you launch grip and stability. RWD rewards skill with better corner rotation and higher top speeds.","verdict":"AWD for consistency and drag racing, RWD for drifting and skilled racers."},
]

TECH_GUIDES = [
    {"title":"FH6 Tuning Guide — Getting Started","slug":"tuning-guide-basics","desc":"How to approach tuning in Forza Horizon 6 without getting overwhelmed. From tire pressure to final drive — what matters most.","content":["Start with tire pressure — it's the most impactful change","Adjust gearing for the type of racing you do most","Anti-roll bars affect turn-in response dramatically","Don't touch aerodynamics until you've mastered the basics","Test your tune on a short circuit you know well","Make one change at a time and test it"]},
    {"title":"How PI (Performance Index) Works in FH6","slug":"pi-performance-index-guide","desc":"Understanding the Performance Index system — how PI is calculated and how to optimize your build.","content":["PI is a weighted score across speed, handling, acceleration, launch, and braking","Engine swaps change PI dramatically — consider class restrictions","Sometimes a lower PI car handles better than a higher PI one","Upgrading tires has outsized impact on PI calculation","Aero parts often give more PI than the downforce is worth","Weight reduction helps PI without affecting class restrictions"]},
    {"title":"Best Tuning Setups for Drag Racing","slug":"drag-racing-tuning-setups","desc":"Specific tuning advice for quarter-mile and half-mile drag racing in FH6.","content":["Soften rear springs to squat on launch — more weight transfer","Set final drive so you hit redline just past the finish line","Maximum front negative camber for straight-line stability","Drag tires are non-negotiable for competitive times","AWD conversions are almost always faster in drag racing","Lower tire pressure to 18-20 PSI for maximum contact patch"]},
    {"title":"Drivetrain Swap Guide","slug":"drivetrain-swap-guide","desc":"When and why to swap your drivetrain — AWD, RWD, or FWD conversions explained.","content":["AWD swap: best for drag racing and mixed-surface events","RWD swap: better for drifting and lightweight track cars","FWD swap: rarely recommended but helps certain lightweight builds","Drivetrain swaps affect PI significantly — plan your class","Some cars lose character after a swap — test before committing","Engine position also matters: front-engine AWD handles differently than mid-engine AWD"]},
    {"title":"Suspension Tuning Deep Dive","slug":"suspension-tuning-deep-dive","desc":"Advanced suspension tuning — springs, dampers, anti-roll bars, and alignment explained.","content":["Spring rate: stiffer = more responsive, softer = more grip on bumps","Ride height: lower = better cornering, too low = bottoming out","Bump stiffness: controls how fast the suspension compresses","Rebound stiffness: controls how fast it extends back","Camber: negative camber improves cornering grip","Toe: slight toe-in for stability, toe-out for turn-in response","Caster: more caster = better high-speed stability"]},
    {"title":"Gearing and Differential Setup","slug":"gearing-differential-setup","desc":"How to adjust gear ratios and differential settings for different race types.","content":["Shorter final drive = faster acceleration, lower top speed","Longer final drive = higher top speed, slower acceleration","Adjust individual gears for specific track sections","Differential accel: higher percentage = more lock = better traction","Differential decel: lower percentage = easier turn-in","For drifting: max accel lock, minimum decel lock","For circuit racing: 60-70% accel, 30-40% decel is a good start"]},
    {"title":"Aerodynamics and Downforce Tuning","slug":"aerodynamics-downforce-tuning","desc":"How to balance front and rear downforce for optimal handling.","content":["More front downforce = sharper turn-in, less top speed","More rear downforce = better high-speed stability","FH6 aero model favors balanced setups for most tracks","Speed tracks: minimum downforce for maximum top speed","Technical circuits: add downforce for cornering confidence","Adjust based on the track — there's no universal best setup"]},
    {"title":"Tire and Wheel Optimization","slug":"tire-wheel-optimization","desc":"Choosing the right tires and wheels for every racing scenario.","content":["Race tires: best overall for circuit and road racing","Semi-slicks: compromise between grip and PI cost","Street tires: lower PI means more power budget elsewhere","Off-road tires: mandatory for cross-country and dirt events","Wheel size affects unsprung weight — lighter is better","Tire width upgrade is almost always worth the PI cost"]},
]

# ══════════════════════════════════════════════════════════════════
# PAGE GENERATORS
# ══════════════════════════════════════════════════════════════════

def gen_brand_page(brand):
    cars_html = ""
    for c in brand["cars"]:
        cars_html += f'''<div class="car-card">
<a href="../vehicles/{c["slug"]}.html"><h3>{c["name"]} ({c["year"]})</h3></a>
<p>Class: {c["class"]} | PI: {c["pi"]}</p>
</div>'''
    body = f'''
<h1>{brand["name"]} in Forza Horizon 6</h1>
<p><strong>Country:</strong> {brand["country"]} | <strong>Founded:</strong> {brand["founded"]}</p>
<img src="../images/brands/{brand["slug"]}.svg" alt="{brand["name"]}" width="48" height="48" style="margin:1rem 0;">
<p>{random.choice(OPENERS)} {brand["name"]} in FH6 — {brand["blurb"].lower()}</p>
<p>{random.choice(TRANSITIONS)} {brand["name"]} brings {len(brand["cars"])} vehicle{"s" if len(brand["cars"])>1 else ""} to Forza Horizon 6, each with its own character and performance profile. Whether you're collecting, racing, or just cruising, {brand["name"]} has something to offer.</p>
<h2>Available Vehicles</h2>
<div class="car-grid">{cars_html}</div>
<h2>What Makes {brand["name"]} Special</h2>
<p>{random.choice(TIP_PHRASES).capitalize()} when driving {brand["name"]} vehicles. The {random.choice(["handling","acceleration","top speed","balance","responsiveness"])} is what sets these cars apart. {random.choice(PROS_PHRASES)} is something you'll notice right away.</p>
<p>In terms of tuning, {random.choice(TUNING_PHRASES)} can make a noticeable difference on {brand["name"]} cars. {random.choice(TRANSITIONS)} {random.choice(CONS_PHRASES)} if you push too hard without proper setup.</p>
<h2>Best Events for {brand["name"]}</h2>
<p>{brand["name"]} cars perform well in <a href="../guides/road-racing.html">road racing</a> events. Some models also excel in <a href="../guides/drifting.html">drift zones</a> with the right setup.</p>
<p><a href="../cars.html">&larr; Back to All Cars</a></p>
<p>{random.choice(CLOSERS)}</p>'''
    return wrap(f"{brand['name']} Cars in FH6", f"Every {brand['name']} vehicle in Forza Horizon 6 — specs, best events, and tuning tips.", body)

def gen_class_page(cls):
    cars_html = ""
    for slug in cls["best_cars"]:
        name = slug.replace("-"," ").title()
        cars_html += f'<li><a href="../vehicles/{slug}.html">{name}</a></li>'
    body = f'''
<h1>{cls["name"]} Cars — FH6 Tier List</h1>
<p><strong>PI Range:</strong> {cls["pi"]}</p>
<p>{random.choice(OPENERS)} {cls["name"]} in Forza Horizon 6. {cls["desc"]}</p>
<p>{random.choice(TRANSITIONS)} This class is where you'll find the {random.choice(["best balance","sweet spot","peak competition","most variety"])} of performance and driveability. {random.choice(TIP_PHRASES).capitalize()} if you want to compete at this level.</p>
<h2>Best Cars in {cls["name"]}</h2>
<ul>{cars_html if cars_html else "<li>Check our <a href=\"../cars.html\">full car list</a> for options.</li>"}</ul>
<h2>Tuning for {cls["name"]}</h2>
<p>At this PI level, {random.choice(TUNING_PHRASES)} is a common adjustment. {random.choice(TRANSITIONS)} {random.choice(PROS_PHRASES)}, but {random.choice(CONS_PHRASES)} if the setup isn't right.</p>
<h2>Best Events</h2>
<p>{cls["name"]} vehicles are typically competitive in <a href="../guides/road-racing.html">road racing</a> and <a href="../guides/street-racing.html">street racing</a>. Check the <a href="../map.html">interactive map</a> for event locations.</p>
<p><a href="../cars.html">&larr; Back to All Cars</a> | <a href="road-racing.html">Road Racing Guide &rarr;</a></p>
<p>{random.choice(CLOSERS)}</p>'''
    return wrap(f"{cls['name']} Tier List — Best Cars in FH6", f"{cls['name']} car rankings for Forza Horizon 6 — best vehicles, tuning tips, and event recommendations.", body)

def gen_race_type_page(rt):
    cars_html = ""
    for slug in rt["cars"]:
        name = slug.replace("-"," ").title()
        cars_html += f'<li><a href="../vehicles/{slug}.html">{name}</a></li>'
    tips_html = "".join(f"<li>{t}</li>" for t in rt["tips"])
    body = f'''
<h1>{rt["name"]} Guide — Forza Horizon 6</h1>
<p>{random.choice(OPENERS)} {rt["name"].lower()} in FH6. {rt["desc"]}</p>
<p>{random.choice(TRANSITIONS)} {rt["name"]} is one of the {random.choice(["most rewarding","most challenging","most popular","most technical"])} event types in the game. {random.choice(TIP_PHRASES).capitalize()} and you'll see your results improve quickly.</p>
<h2>Best Car Class: {rt["best_class"]}</h2>
<p>For {rt["name"].lower()}, {rt["best_class"]} class vehicles give you the best combination of speed and control. Here are our top picks:</p>
<ul>{cars_html}</ul>
<h2>Tips & Strategy</h2>
<ul>{tips_html}</ul>
<h2>Recommended Upgrades</h2>
<p>{random.choice(TUNING_PHRASES).capitalize()} is a good starting point for {rt["name"].lower()}. {random.choice(TRANSITIONS)} {random.choice(PROS_PHRASES)} when you get the tune right, but {random.choice(CONS_PHRASES)} when you don't.</p>
<p><a href="../map.html">&larr; Find Events on Map</a> | <a href="road-racing.html">Road Racing Guide &rarr;</a></p>
<p>{random.choice(CLOSERS)}</p>'''
    return wrap(f"{rt['name']} — FH6 Complete Guide", f"How to win at {rt['name']} in Forza Horizon 6 — best cars, tuning setups, and pro tips.", body)

def gen_barn_find_page(bf):
    body = f'''
<h1>{bf["name"]} Barn Find — FH6 Guide</h1>
<p><strong>Location:</strong> {bf["region"]} | <strong>Year:</strong> {bf["year"]} | <strong>Value:</strong> {bf["value"]}</p>
<p>{random.choice(OPENERS)} the {bf["name"]} barn find in Forza Horizon 6. {bf["desc"]}</p>
<p>{random.choice(TRANSITIONS)} Finding and restoring this car is one of the {random.choice(["most satisfying","coolest","most rewarding","most worthwhile"])} things you can do in FH6. The restoration costs {bf["restore_cost"]} and takes about {bf["restore_time"]}, but the end result is absolutely worth it.</p>
<h2>How to Find the {bf["name"]}</h2>
<p>The barn is located in the <strong>{bf["region"]}</strong> area. {random.choice(TIP_PHRASES).capitalize()} while exploring the area — the barn rumor will trigger when you're close. Look for the distinctive purple barn find circle on your <a href="../map.html">map</a>.</p>
<h2>Restoration Details</h2>
<ul>
<li><strong>Cost:</strong> {bf["restore_cost"]}</li>
<li><strong>Time:</strong> {bf["restore_time"]}</li>
<li><strong>Market Value:</strong> {bf["value"]}</li>
</ul>
<h2>Is It Worth Restoring?</h2>
<p>{random.choice(TRANSITIONS)} With a market value of {bf["value"]}, this is {random.choice(["an absolute steal","a solid investment","well worth the cost","a no-brainer"])}. {random.choice(PROS_PHRASES)} once it's fully restored.</p>
<p><a href="../map.html">&larr; Back to Map</a> | <a href="barn-finds.html">All Barn Finds &rarr;</a></p>
<p>{random.choice(CLOSERS)}</p>'''
    return wrap(f"{bf['name']} Barn Find Location — FH6", f"Where to find and how to restore the {bf['name']} barn find in Forza Horizon 6.", body)

def gen_house_page(h):
    body = f'''
<h1>{h["name"]} — FH6 Player House Guide</h1>
<p><strong>Location:</strong> {h["region"]} | <strong>Price:</strong> {h["cost"]}</p>
<p>{random.choice(OPENERS)} {h["name"]} in Forza Horizon 6. {h["desc"]}</p>
<p>{random.choice(TRANSITIONS)} At {h["cost"]}, this house is {random.choice(["a bargain","well-priced","a solid investment","worth every credit","a steal for what you get"])}. The key perk: <strong>{h["bonus"]}</strong>.</p>
<h2>Location</h2>
<p>Situated in the <strong>{h["region"]}</strong> area, {h["name"]} gives you easy access to {random.choice(["nearby events","great driving roads","scenic routes","quick travel points","the festival hub"])}. Check the <a href="../map.html">interactive map</a> for exact location.</p>
<h2>Perk: {h["bonus"]}</h2>
<p>{random.choice(TRANSITIONS)} This bonus is {random.choice(["a game-changer for progression","super useful early on","great for late-game grinding","one of the best perks in the game","more valuable than it sounds"])}. {random.choice(TIP_PHRASES).capitalize()} after unlocking this house for maximum benefit.</p>
<h2>Should You Buy It?</h2>
<p>{random.choice(TRANSITIONS)} If you're {random.choice(["serious about progressing","building your collection","looking to save credits","aiming for 100% completion"])}, {h["name"]} is {random.choice(["a must-buy","highly recommended","well worth considering","a priority purchase"])}.</p>
<p><a href="../map.html">&larr; Back to Map</a> | <a href="houses.html">All Player Houses &rarr;</a></p>
<p>{random.choice(CLOSERS)}</p>'''
    return wrap(f"{h['name']} Player House — FH6 Guide", f"Should you buy {h['name']} in Forza Horizon 6? Price, location, perks, and review.", body)

def gen_comparison_page(cmp):
    cars_html = ""
    for slug in cmp["cars"]:
        name = slug.replace("-"," ").title()
        cars_html += f'<li><a href="../vehicles/{slug}.html">{name}</a></li>'
    body = f'''
<h1>{cmp["title"]}</h1>
<p><strong>{cmp["question"]}</strong></p>
<p>{random.choice(OPENERS)} this comparison. {cmp["desc"]}</p>
<p>{random.choice(TRANSITIONS)} This is a question a lot of players have, especially when deciding which car to invest credits and upgrades into.</p>
<h2>The Contenders</h2>
<ul>{cars_html}</ul>
<h2>Head-to-Head Breakdown</h2>
<p>{random.choice(TRANSITIONS)} {cmp["desc"].split('.')[0]}. {random.choice(PROS_PHRASES)} on one side, and {random.choice(CONS_PHRASES)} to consider on the other.</p>
<p>In terms of pure numbers, you'll want to look at the PI rating, top speed, and handling stats on each car's page. But numbers don't tell the whole story — feel matters.</p>
<h2>Verdict</h2>
<p><strong>{cmp["verdict"]}</strong></p>
<p>{random.choice(TRANSITIONS)} {random.choice(TIP_PHRASES).capitalize()} no matter which car you pick. Both are capable in the right hands.</p>
<p><a href="../cars.html">&larr; Back to All Cars</a></p>
<p>{random.choice(CLOSERS)}</p>'''
    return wrap(cmp["title"], f"{cmp['title']} — which is better in Forza Horizon 6? Full comparison with specs and verdict.", body)

def gen_tech_guide_page(tg):
    tips_html = "".join(f"<li>{c}</li>" for c in tg["content"])
    body = f'''
<h1>{tg["title"]}</h1>
<p>{random.choice(OPENERS)} {tg["desc"].lower()}</p>
<p>{random.choice(TRANSITIONS)} {tg["desc"].split('.')[0]}. This guide covers the essentials without the fluff.</p>
<h2>Key Points</h2>
<ul>{tips_html}</ul>
<h2>Going Deeper</h2>
<p>{random.choice(TRANSITIONS)} {random.choice(TUNING_PHRASES)} is something you'll hear a lot. {random.choice(PROS_PHRASES)} when you get the setup dialed in, but it takes trial and error — {random.choice(CONS_PHRASES)} is normal while you're figuring things out.</p>
<p>The best way to learn {tg["title"].lower()} is to pick one car and experiment. Make one change, test it, then adjust. {random.choice(TIP_PHRASES).capitalize()} as you go through the process.</p>
<p><a href="tuning-guide-basics.html">&larr; Tuning Basics</a> | <a href="../cars.html">Browse Cars &rarr;</a></p>
<p>{random.choice(CLOSERS)}</p>'''
    return wrap(tg["title"], tg["desc"], body)

def gen_barn_finds_index():
    cards = ""
    for bf in BARN_FINDS:
        cards += f'''<div class="car-card">
<a href="{bf["slug"]}.html"><h3>{bf["name"]}</h3></a>
<p>{bf["region"]} | Year: {bf["year"]} | Value: {bf["value"]}</p>
</div>'''
    body = f'''
<h1>FH6 Barn Finds — Complete Guide</h1>
<p>{random.choice(OPENERS)} all barn finds in Forza Horizon 6. These hidden classics are scattered across the map, waiting to be restored.</p>
<p>{random.choice(TRANSITIONS)} Barn finds are one of the {random.choice(["best parts of FH6","most addictive features","coolest collection mechanics","highlights of the game"])}. Finding a dusty classic and restoring it to glory never gets old.</p>
<h2>All Barn Finds</h2>
<div class="car-grid">{cards}</div>
<h2>How Barn Finds Work</h2>
<p>{random.choice(TRANSITIONS)} When a barn rumor triggers, a purple circle appears on your <a href="../map.html">map</a>. Drive to the area and look for the barn — it's usually tucked away off the main roads. {random.choice(TIP_PHRASES).capitalize()} if you're having trouble spotting one.</p>
<p>After finding the barn, you'll need to pay restoration costs and wait real time (or pay to speed it up). The restored car is then added to your garage.</p>
<p><a href="../map.html">&larr; Back to Map</a></p>
<p>{random.choice(CLOSERS)}</p>'''
    return wrap("FH6 Barn Finds — All Locations & Cars", "Every barn find in Forza Horizon 6 — locations, restoration costs, and car values.", body)

def gen_houses_index():
    cards = ""
    for h in HOUSES:
        cards += f'''<div class="car-card">
<a href="{h["slug"]}.html"><h3>{h["name"]}</h3></a>
<p>{h["region"]} | Price: {h["cost"]} | Bonus: {h["bonus"]}</p>
</div>'''
    body = f'''
<h1>FH6 Player Houses — All Locations & Perks</h1>
<p>{random.choice(OPENERS)} player houses in Forza Horizon 6. Each house comes with unique bonuses that affect your gameplay.</p>
<p>{random.choice(TRANSITIONS)} Choosing which houses to buy and in what order can make a big difference in your progression. Some perks are game-changers, others are nice to have.</p>
<h2>All Player Houses</h2>
<div class="car-grid">{cards}</div>
<h2>Which House Should You Buy First?</h2>
<p>{random.choice(TRANSITIONS)} If you're starting out, <strong>Casa Bella</strong> at $250,000 with its fast travel discount is the obvious first purchase. After that, <strong>La Granja</strong> for the skill song multiplier helps with XP grinding, and <strong>Castillo del Sol</strong> unlocks barn find hints — essential for collectors.</p>
<p><a href="../map.html">&larr; Back to Map</a></p>
<p>{random.choice(CLOSERS)}</p>'''
    return wrap("FH6 Player Houses — Best Houses to Buy", "Every player house in Forza Horizon 6 — prices, locations, perks, and which ones to buy first.", body)

# ══════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════

def main():
    pages = 0

    # 26 brand overviews
    for b in BRANDS:
        write_page(os.path.join(BASE, "brands", f"{b['slug']}.html"), gen_brand_page(b))
        pages += 1
        print(f"  brand/{b['slug']}.html")

    # 6 class tier lists
    for c in CLASSES:
        write_page(os.path.join(BASE, "guides", f"{c['slug']}.html"), gen_class_page(c))
        pages += 1
        print(f"  guides/{c['slug']}.html")

    # 5 race type guides
    for rt in RACE_TYPES:
        write_page(os.path.join(BASE, "guides", f"{rt['slug']}.html"), gen_race_type_page(rt))
        pages += 1
        print(f"  guides/{rt['slug']}.html")

    # 5 barn find pages
    for bf in BARN_FINDS:
        write_page(os.path.join(BASE, "guides", f"{bf['slug']}.html"), gen_barn_find_page(bf))
        pages += 1
        print(f"  guides/{bf['slug']}.html")

    # Barn finds index
    write_page(os.path.join(BASE, "guides", "barn-finds.html"), gen_barn_finds_index())
    pages += 1
    print(f"  guides/barn-finds.html")

    # 6 house guides
    for h in HOUSES:
        write_page(os.path.join(BASE, "guides", f"{h['slug']}.html"), gen_house_page(h))
        pages += 1
        print(f"  guides/{h['slug']}.html")

    # Houses index
    write_page(os.path.join(BASE, "guides", "houses.html"), gen_houses_index())
    pages += 1
    print(f"  guides/houses.html")

    # 10 comparison articles
    for cmp in COMPARISONS:
        write_page(os.path.join(BASE, "guides", f"{cmp['slug']}.html"), gen_comparison_page(cmp))
        pages += 1
        print(f"  guides/{cmp['slug']}.html")

    # 8 tech guides
    for tg in TECH_GUIDES:
        write_page(os.path.join(BASE, "guides", f"{tg['slug']}.html"), gen_tech_guide_page(tg))
        pages += 1
        print(f"  guides/{tg['slug']}.html")

    print(f"\nDone. {pages} pages generated.")

if __name__ == "__main__":
    main()
