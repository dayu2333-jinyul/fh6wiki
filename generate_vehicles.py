#!/usr/bin/env python3
"""FH6 Wiki 车型页批量生成器 - 模拟真人车迷写作风格"""
import json, os, random, textwrap

BASE = "/Users/jin/Desktop/sites/内容站/fh6wiki"

# ============ 语料库 ============

MANUFACTURER_BLURBS = {
    "Acura": "Honda's premium arm has been on a roll lately, and the NSX is the poster child for that resurgence.",
    "Aston Martin": "Aston Martin makes cars that look fast standing still. The Valkyrie takes that idea to its logical extreme.",
    "Audi": "Audi's been pumping out some seriously quick stuff lately, and this one's no exception.",
    "BMW": "BMW's M division rarely misses, and when they get it right, the result is something you remember.",
    "Bugatti": "Bugatti doesn't really do 'subtle.' Every car they make is an event.",
    "Chevrolet": "Chevy's performance lineup is stupid good right now. Like, 'how do they sell these at this price' good.",
    "Dodge": "Dodge is the last brand on earth still asking 'what if we just put more horsepower in it?' and honestly, respect.",
    "Ferrari": "Ferrari doesn't make cars. They make obsessions. This one's been turning heads since day one.",
    "Ford": "Ford's been on an absolute tear with their performance cars. The kind of tear that makes competitors nervous.",
    "Hennessey": "Hennessey looks at factory supercars and thinks 'cute, but it needs more.' The Venom F5 is what happens when that thought becomes a car.",
    "Honda": "Honda's Type R badge means something. It's not just a trim level, it's a promise.",
    "Jaguar": "Jaguar has a way of making cars that feel special even when they're standing still. The XJ220 is no different.",
    "Koenigsegg": "Koenigsegg operates in a different reality than the rest of the auto industry. Their 'family car' has 1700 hp.",
    "Lamborghini": "Lamborghini's whole brand is built on making you feel something. Usually that something is 'oh god slow down.'",
    "Lotus": "Lotus follows Colin Chapman's philosophy religiously: simplify, then add lightness. The Evija adds 2000 electric horsepower to that equation.",
    "Mazda": "Mazda's the brand that other car companies study when they want to understand 'feel.' The RX-7 is their masterpiece.",
    "McLaren": "McLaren's Formula 1 DNA bleeds into everything they build. You can feel it in the steering, the brakes, the way the car rotates.",
    "Mercedes": "Mercedes-AMG has been on a warpath lately. The ONE is basically a Formula 1 car with license plates.",
    "Mitsubishi": "Mitsubishi's golden era gave us some of the most beloved cars in rally history. The Evo IX is peak Mitsubishi.",
    "Nissan": "Nissan's Z and GT-R families are the kind of cars people put posters of on their walls. And for good reason.",
    "Pagani": "Pagani doesn't build cars. They build rolling art installations that happen to do 230 mph.",
    "Porsche": "Porsche's engineering philosophy is basically 'make it better, then make it better again.' It's annoying how good they are at this.",
    "Subaru": "Subaru's all-wheel-drive system is the stuff of legend. Pair it with a boxer engine and you've got something special.",
    "Toyota": "Toyota spent decades being 'the reliable one,' then decided to remind everyone they also know how to make cars that are properly fun.",
    "Volkswagen": "VW's Golf R is the car you recommend when someone wants one car that does literally everything. It's the Swiss Army knife of the hot hatch world.",
}

RATING_NOTES_POOL = {
    "Speed": [
        "Top end is strong, pulls hard past 150 mph",
        "Aero drag kicks in around 180, but up to that point it's phenomenal",
        "Not the highest top speed in class, but more than enough for any race",
        "Gearing is well-spaced for both circuits and sprint races",
        "Monster on the straights, will walk most cars in its class",
        "Upper end tapers off a bit — tune the final drive to fix this",
        "Respectable, not class-leading. Gets the job done",
        "Straight-line speed is addictive. You'll find yourself ignoring corners just to feel it pull",
    ],
    "Handling": [
        "Turns in like it can read your mind. Mid-corner grip is obscene",
        "Rear end gets a little loose if you're too aggressive on throttle",
        "Front-end bite is incredible. You can carry speed through corners that should be impossible",
        "A bit of understeer at the limit, but easily fixed with a sway bar tweak",
        "Feels lighter than the spec sheet says it should. Rotation is crisp and predictable",
        "On rails. The chassis communicates everything the tires are doing",
        "Settles nicely mid-corner. You can adjust your line with the throttle without drama",
        "Takes a corner or two to warm up, but once the tires are hot it's point-and-shoot",
    ],
    "Acceleration": [
        "Launches hard out of slow corners, the kind of pull that pins you to the seat",
        "Mid-range torque is the sweet spot — 3rd and 4th gear pulls are brutal",
        "Turbo lag is minimal, boost comes on smooth and early in the rev range",
        "NA engine builds power linearly — you get what you put in, and it rewards commitment",
        "Gear shifts are snappy enough that you don't lose momentum between corners",
        "60-130 mph is where this car lives. Highway pulls are basically unfair",
        "EV torque means instant response. No lag, no drama, just go",
        "Loses a bit of steam above 120 mph. For circuit racing it's not an issue, but on long straights you'll notice",
    ],
    "Launch": [
        "AWD grip means you can floor it from a dead stop and it just... goes",
        "Best launch control in its class. Set it, hold it, and watch the gap grow",
        "Takes some finesse — too much wheelspin off the line if you're not careful",
        "Rear-engine layout puts weight exactly where you want it for a standing start",
        "Sticky tires and good weight transfer make for consistently strong launches",
        "Mid-engine balance pays off here. Weight shifts rearward and the tires hook up immediately",
        "Electric motors give perfect traction control. Every launch is identical and devastating",
        "Needs a bit of throttle modulation, but once you find the sweet spot it's consistent",
    ],
    "Braking": [
        "Carbon ceramics bite hard and don't fade. You can brake later than almost anything in class",
        "Pedal feel is firm and progressive. Trail braking is intuitive right out of the box",
        "Stopping power is good, not great. Upgrading pads helps a lot",
        "ABS calibration is spot-on. You can trust the electronics to sort out threshold braking",
        "Stops shorter than the numbers suggest. The aero package helps more than you'd think",
        "Consistent lap after lap. No fade even after 20 minutes of pushing hard",
        "Brake balance is a bit front-biased from factory. Move it rearward a few percent for better rotation",
        "The regen braking on EVs takes some getting used to, but once you adapt it's a weapon",
    ],
    "Off-Road": [
        "This is a tarmac car. Dirt is not its friend and it doesn't pretend otherwise",
        "Safari build? Maybe. Stock? Absolutely not. Stick to pavement",
        "Surprisingly capable on packed dirt. Deep sand or mud, not so much",
        "Rally suspension soaks up bumps that would destroy a normal car. You can push hard off-road",
        "Ground clearance is the limiting factor. Everything else works, but you'll bottom out on big jumps",
        "It'll do it, but you won't enjoy it. The car won't either",
        "Actually fun on gravel with the right tires. Who knew?",
        "Off-road rating is generous. In reality, you'll want a dedicated rally car for anything serious",
    ],
}

PRO_CONS_POOL = {
    "pros": [
        "Absolutely glued to the road in medium and high-speed corners",
        "Engine note is intoxicating — one of the best sounding cars in the game",
        "Power delivery is smooth and predictable, making it easy to drive fast",
        "Stock tune is surprisingly competitive. You can win races without touching the upgrade menu",
        "PI efficiency is excellent — punches well above its number in the right hands",
        "Versatile across multiple race types. Build it for road, street, or even rally",
        "Cockpit view is gorgeous and well-modeled. Immersion factor is off the charts",
        "Aftermarket support in-game is deep. You can build this car 10 different ways",
        "Weight distribution is near perfect. The car does exactly what you ask of it",
        "Aero package actually works. You can feel the downforce in high-speed sweepers",
        "Gearing is spot-on out of the box. No awkward gaps in the powerband",
        "Brake feel is telepathic. Trail braking into corners is instinctive",
        "Stability under braking is remarkable — the rear end stays planted",
        "Turn-in response is immediate. The front end goes exactly where you point it",
        "One of those cars that makes you a better driver just by being in it",
        "Rarity factor in-game means you'll stand out in online lobbies",
        "Tire wear is surprisingly good. Can push hard for longer stints",
        "Sounds like motorsport. The audio team earned their paycheck on this one",
    ],
    "cons": [
        "PI rating is a bit inflated — struggles against top-tier cars in the same class",
        "Rear tires give up if you're not smooth with the throttle. Punishes ham-fisted driving",
        "Upgrade costs add up fast. Budget another 200k CR to make it truly competitive",
        "Hard to get. If you missed the seasonal event, you're stuck refreshing the auction house",
        "Stock tires are a letdown. Budget for a tire upgrade before you take it online",
        "Understeer on corner entry when you carry too much speed. Trail braking helps but doesn't cure it",
        "Top speed is the Achilles heel. On tracks with long straights you'll get walked",
        "Gearing is too tall in 5th and 6th. A transmission swap fixes it but costs PI",
        "Wheelspin prone in 1st and 2nd. Short-shifting helps but it's annoying to manage",
        "Feels heavy in transition. Quick direction changes upset the chassis more than they should",
        "A bit one-dimensional. Excels at one thing, mediocre at everything else",
        "Fuel consumption is rough in longer races. Plan your pit strategy accordingly",
        "Visibility in cockpit view is not great. A-pillars block your apex view",
        "Stock suspension is too soft for serious track work. Budget for coilovers",
        "No Forza aero options, which limits tuning flexibility in higher classes",
        "Brake fade starts creeping in after 5-6 hard laps. Not catastrophic, but noticeable",
        "Launch control is inconsistent. Sometimes it hooks, sometimes it spins",
        "Oversteer on lift-off can catch you out if you're not paying attention mid-corner",
    ],
}

ACQUISITION_PHRASES = {
    "Autoshow": [
        "Available from the Autoshow for {price} CR. No seasonal restrictions — walk in and drive out.",
        "You can grab this one at the Autoshow for {price} CR. Good value considering what you get.",
        "Straight from the Autoshow at {price} CR. Price is a bit steep but it holds value well.",
        "On sale at the Autoshow for {price} CR. Worth every credit if you ask me.",
        "Autoshow listing: {price} CR. Not cheap, but name another car in this class at this price.",
    ],
    "Seasonal": [
        "Was a seasonal playlist reward in Series {series}. If you missed it, the Auction House is your best bet.",
        "Seasonal exclusive from Series {series}. These pop up in the Forzathon Shop occasionally, so keep an eye out.",
        "Originally a {pts}-point seasonal reward. Prices on the Auction House have settled down now, so it's not impossible to find.",
        "Dropped as a seasonal championship prize. Worth the grind if it comes back around.",
    ],
    "Wheelspin": [
        "Rare Wheelspin drop — roughly 2% chance. Don't hold your breath, but it happens.",
        "Wheelspin-only acquisition. I've seen people pull it in 5 spins and people still trying after 500. RNG is cruel.",
        "Super Wheelspin exclusive. The drop rate isn't great, but when it hits, it HITS.",
        "Wheelspin luck required. Pro tip: save your super wheelspins and open them in bulk. Doesn't change the odds, but it feels better.",
    ],
}

BEST_EVENT_NOTES_POOL = {
    "S-Tier": [
        "This is where the car lives. If you're not using it for this, you're leaving time on the table.",
        "Genuinely one of the best cars in the game for this event type. Full stop.",
        "The meta pick, and for good reason. Dominant in the right hands.",
    ],
    "A-Tier": [
        "Strong choice. Not quite meta-defining, but you'll podium consistently with it.",
        "Very capable. A few setup tweaks away from being truly elite.",
        "Does everything right. Not the flashiest pick, but it delivers lap after lap.",
    ],
    "B-Tier": [
        "Usable, not optimal. You can win with it, but you're working harder than the competition.",
        "Middle of the pack. It'll get the job done, but there are better options in this class.",
        "Fine for casual play. If you're grinding rivals leaderboards though, look elsewhere.",
    ],
    "C-Tier": [
        "Technically possible. You'll be fighting the car more than the competition.",
        "Not its natural habitat. Bring it here for fun, not for wins.",
        "Can be made to work with a dedicated tune, but honestly why bother when other cars exist.",
    ],
    "D-Tier": [
        "Don't. Just... don't. The car hates it and you will too.",
        "Wrong tool for the job. Like using a scalpel to chop firewood.",
        "Painful experience. Bring a different car and save yourself the frustration.",
    ],
}

# ============ 新车数据 (33辆) ============

NEW_CARS = [
    {"name":"Acura NSX","slug":"acura-nsx","manufacturer":"Acura","year":2024,"class":"S1","drivetrain":"AWD","power":"573 hp","weight":"1,725 kg","engine":"3.5L Twin-Turbo V6 + 3 Electric Motors","speed":7.8,"handling":8.5,"accel":8.2,"launch":9.0,"braking":8.3,"offroad":2.0,"pi":865,"price":"170,000","acq_type":"autoshow"},
    {"name":"Aston Martin Valkyrie","slug":"aston-martin-valkyrie","manufacturer":"Aston Martin","year":2024,"class":"S2","drivetrain":"RWD","power":"1,160 hp","weight":"1,030 kg","engine":"6.5L Naturally Aspirated V12 + Hybrid","speed":9.8,"handling":9.7,"accel":9.5,"launch":8.5,"braking":9.6,"offroad":2.0,"pi":985,"price":"3,000,000","acq_type":"autoshow"},
    {"name":"Aston Martin DB11","slug":"aston-martin-db11","manufacturer":"Aston Martin","year":2024,"class":"S1","drivetrain":"RWD","power":"630 hp","weight":"1,770 kg","engine":"5.2L Twin-Turbo V12","speed":8.5,"handling":7.8,"accel":8.0,"launch":7.5,"braking":7.8,"offroad":2.5,"pi":830,"price":"220,000","acq_type":"autoshow"},
    {"name":"Audi RS e-tron GT","slug":"audi-rs-e-tron-gt","manufacturer":"Audi","year":2024,"class":"S1","drivetrain":"AWD","power":"637 hp","weight":"2,340 kg","engine":"Dual Electric Motors","speed":8.5,"handling":8.0,"accel":9.5,"launch":9.8,"braking":8.7,"offroad":3.0,"pi":860,"price":"145,000","acq_type":"autoshow"},
    {"name":"BMW M5 CS","slug":"bmw-m5-cs","manufacturer":"BMW","year":2024,"class":"S1","drivetrain":"AWD","power":"627 hp","weight":"1,825 kg","engine":"4.4L Twin-Turbo V8","speed":8.8,"handling":8.0,"accel":8.5,"launch":9.0,"braking":8.3,"offroad":3.5,"pi":850,"price":"142,000","acq_type":"autoshow"},
    {"name":"Bugatti Bolide","slug":"bugatti-bolide","manufacturer":"Bugatti","year":2025,"class":"S2","drivetrain":"AWD","power":"1,825 hp","weight":"1,240 kg","engine":"8.0L Quad-Turbo W16","speed":9.9,"handling":9.2,"accel":9.8,"launch":9.7,"braking":9.3,"offroad":1.5,"pi":998,"price":"4,800,000","acq_type":"autoshow"},
    {"name":"Chevrolet Camaro ZL1","slug":"chevrolet-camaro-zl1","manufacturer":"Chevrolet","year":2024,"class":"S1","drivetrain":"RWD","power":"650 hp","weight":"1,770 kg","engine":"6.2L Supercharged V8","speed":8.0,"handling":7.5,"accel":8.0,"launch":7.0,"braking":7.8,"offroad":3.0,"pi":810,"price":"72,000","acq_type":"autoshow"},
    {"name":"Dodge Challenger SRT Demon","slug":"dodge-challenger-srt-demon","manufacturer":"Dodge","year":2024,"class":"S1","drivetrain":"RWD","power":"840 hp","weight":"1,940 kg","engine":"6.2L Supercharged V8 HEMI","speed":8.8,"handling":6.5,"accel":9.0,"launch":6.5,"braking":6.8,"offroad":2.5,"pi":830,"price":"85,000","acq_type":"autoshow"},
    {"name":"Ferrari FXX-K Evo","slug":"ferrari-fxx-k-evo","manufacturer":"Ferrari","year":2024,"class":"S2","drivetrain":"RWD","power":"1,036 hp","weight":"1,155 kg","engine":"6.3L V12 + Electric Motor (HY-KERS)","speed":9.5,"handling":9.5,"accel":9.3,"launch":8.5,"braking":9.4,"offroad":1.8,"pi":980,"price":"2,600,000","acq_type":"autoshow"},
    {"name":"Ferrari LaFerrari","slug":"ferrari-laferrari","manufacturer":"Ferrari","year":2024,"class":"S2","drivetrain":"RWD","power":"950 hp","weight":"1,255 kg","engine":"6.3L V12 + Electric Motor (HY-KERS)","speed":9.3,"handling":9.2,"accel":9.2,"launch":8.5,"braking":9.2,"offroad":2.0,"pi":960,"price":"1,500,000","acq_type":"autoshow"},
    {"name":"Ford Bronco Raptor","slug":"ford-bronco-raptor","manufacturer":"Ford","year":2024,"class":"A","drivetrain":"AWD","power":"418 hp","weight":"2,600 kg","engine":"3.0L Twin-Turbo V6 (EcoBoost)","speed":6.5,"handling":6.0,"accel":6.5,"launch":7.5,"braking":5.8,"offroad":9.5,"pi":720,"price":"75,000","acq_type":"autoshow"},
    {"name":"Ford F-150 Raptor R","slug":"ford-f-150-raptor-r","manufacturer":"Ford","year":2024,"class":"A","drivetrain":"AWD","power":"700 hp","weight":"2,720 kg","engine":"5.2L Supercharged V8","speed":7.0,"handling":5.5,"accel":7.0,"launch":7.8,"braking":5.5,"offroad":9.8,"pi":740,"price":"110,000","acq_type":"autoshow"},
    {"name":"Hennessey Venom F5","slug":"hennessey-venom-f5","manufacturer":"Hennessey","year":2024,"class":"S2","drivetrain":"RWD","power":"1,817 hp","weight":"1,360 kg","engine":"6.6L Twin-Turbo V8 (Fury)","speed":10.0,"handling":8.8,"accel":9.8,"launch":7.5,"braking":8.8,"offroad":1.2,"pi":992,"price":"2,100,000","acq_type":"autoshow"},
    {"name":"Honda Civic Type R","slug":"honda-civic-type-r","manufacturer":"Honda","year":2024,"class":"A","drivetrain":"FWD","power":"315 hp","weight":"1,430 kg","engine":"2.0L Turbocharged Inline-4 (K20C1)","speed":7.0,"handling":8.0,"accel":7.2,"launch":6.8,"braking":7.8,"offroad":4.0,"pi":745,"price":"45,000","acq_type":"autoshow"},
    {"name":"Honda NSX-R","slug":"honda-nsx-r","manufacturer":"Honda","year":1992,"class":"A","drivetrain":"RWD","power":"280 hp","weight":"1,230 kg","engine":"3.0L Naturally Aspirated V6 (VTEC)","speed":6.5,"handling":8.5,"accel":6.8,"launch":6.5,"braking":7.5,"offroad":3.5,"pi":720,"price":"90,000","acq_type":"autoshow"},
    {"name":"Jaguar XJ220","slug":"jaguar-xj220","manufacturer":"Jaguar","year":1993,"class":"S1","drivetrain":"RWD","power":"542 hp","weight":"1,370 kg","engine":"3.5L Twin-Turbo V6","speed":9.0,"handling":7.5,"accel":8.2,"launch":7.0,"braking":7.5,"offroad":2.5,"pi":830,"price":"250,000","acq_type":"autoshow"},
    {"name":"Koenigsegg Gemera","slug":"koenigsegg-gemera","manufacturer":"Koenigsegg","year":2024,"class":"S2","drivetrain":"AWD","power":"1,700 hp","weight":"1,850 kg","engine":"2.0L Twin-Turbo 3-Cylinder + 3 Electric Motors","speed":9.7,"handling":9.3,"accel":9.8,"launch":10.0,"braking":9.5,"offroad":2.5,"pi":990,"price":"1,700,000","acq_type":"autoshow"},
    {"name":"Lamborghini Aventador SVJ","slug":"lamborghini-aventador-svj","manufacturer":"Lamborghini","year":2024,"class":"S2","drivetrain":"AWD","power":"770 hp","weight":"1,525 kg","engine":"6.5L Naturally Aspirated V12","speed":9.2,"handling":9.0,"accel":8.8,"launch":9.2,"braking":9.0,"offroad":2.0,"pi":940,"price":"520,000","acq_type":"autoshow"},
    {"name":"Lamborghini Sian FKP 37","slug":"lamborghini-sian-fkp-37","manufacturer":"Lamborghini","year":2024,"class":"S2","drivetrain":"AWD","power":"819 hp","weight":"1,595 kg","engine":"6.5L V12 + Supercapacitor Hybrid","speed":9.3,"handling":9.0,"accel":9.5,"launch":9.5,"braking":9.2,"offroad":2.0,"pi":955,"price":"3,600,000","acq_type":"autoshow"},
    {"name":"Lotus Evija","slug":"lotus-evija","manufacturer":"Lotus","year":2025,"class":"S2","drivetrain":"AWD","power":"2,011 hp","weight":"1,680 kg","engine":"Quad Electric Motors","speed":9.6,"handling":9.0,"accel":10.0,"launch":10.0,"braking":9.5,"offroad":2.5,"pi":988,"price":"2,200,000","acq_type":"autoshow"},
    {"name":"Mazda RX-7 Spirit R","slug":"mazda-rx-7-spirit-r","manufacturer":"Mazda","year":2002,"class":"A","drivetrain":"RWD","power":"276 hp","weight":"1,270 kg","engine":"1.3L Twin-Turbo Rotary (13B-REW)","speed":7.0,"handling":8.2,"accel":7.0,"launch":6.5,"braking":7.0,"offroad":3.5,"pi":710,"price":"38,000","acq_type":"autoshow"},
    {"name":"McLaren 720S","slug":"mclaren-720s","manufacturer":"McLaren","year":2024,"class":"S2","drivetrain":"RWD","power":"710 hp","weight":"1,283 kg","engine":"4.0L Twin-Turbo V8 (M840T)","speed":9.0,"handling":9.2,"accel":9.0,"launch":8.5,"braking":9.0,"offroad":2.0,"pi":930,"price":"310,000","acq_type":"autoshow"},
    {"name":"Mercedes-AMG ONE","slug":"mercedes-amg-one","manufacturer":"Mercedes","year":2024,"class":"S2","drivetrain":"AWD","power":"1,063 hp","weight":"1,695 kg","engine":"1.6L Turbo V6 (F1-derived) + 4 Electric Motors","speed":9.5,"handling":9.8,"accel":9.5,"launch":9.8,"braking":9.7,"offroad":2.0,"pi":995,"price":"2,750,000","acq_type":"autoshow"},
    {"name":"Mitsubishi Lancer Evo IX","slug":"mitsubishi-lancer-evo-ix","manufacturer":"Mitsubishi","year":2006,"class":"A","drivetrain":"AWD","power":"286 hp","weight":"1,410 kg","engine":"2.0L Turbocharged Inline-4 (4G63)","speed":6.5,"handling":8.0,"accel":7.2,"launch":8.5,"braking":7.2,"offroad":7.0,"pi":710,"price":"28,000","acq_type":"autoshow"},
    {"name":"Nissan 370Z Nismo","slug":"nissan-370z-nismo","manufacturer":"Nissan","year":2020,"class":"A","drivetrain":"RWD","power":"350 hp","weight":"1,480 kg","engine":"3.7L Naturally Aspirated V6 (VQ37VHR)","speed":7.2,"handling":7.5,"accel":7.0,"launch":6.8,"braking":7.5,"offroad":3.0,"pi":720,"price":"46,000","acq_type":"autoshow"},
    {"name":"Nissan GT-R R34","slug":"nissan-gt-r-r34","manufacturer":"Nissan","year":2002,"class":"A","drivetrain":"AWD","power":"330 hp","weight":"1,540 kg","engine":"2.6L Twin-Turbo Inline-6 (RB26DETT)","speed":7.5,"handling":7.8,"accel":7.5,"launch":8.8,"braking":7.5,"offroad":4.5,"pi":740,"price":"65,000","acq_type":"autoshow"},
    {"name":"Pagani Huayra R","slug":"pagani-huayra-r","manufacturer":"Pagani","year":2024,"class":"S2","drivetrain":"RWD","power":"850 hp","weight":"1,050 kg","engine":"6.0L Naturally Aspirated V12 (HWA)","speed":9.3,"handling":9.8,"accel":9.2,"launch":7.8,"braking":9.5,"offroad":1.5,"pi":985,"price":"3,100,000","acq_type":"autoshow"},
    {"name":"Porsche 911 Turbo S","slug":"porsche-911-turbo-s","manufacturer":"Porsche","year":2024,"class":"S1","drivetrain":"AWD","power":"640 hp","weight":"1,640 kg","engine":"3.8L Twin-Turbo Flat-6","speed":9.0,"handling":8.8,"accel":9.2,"launch":9.8,"braking":9.0,"offroad":3.0,"pi":890,"price":"205,000","acq_type":"autoshow"},
    {"name":"Porsche Taycan Turbo S","slug":"porsche-taycan-turbo-s","manufacturer":"Porsche","year":2024,"class":"S1","drivetrain":"AWD","power":"750 hp","weight":"2,305 kg","engine":"Dual Electric Motors","speed":8.5,"handling":8.2,"accel":9.5,"launch":9.8,"braking":8.8,"offroad":3.5,"pi":870,"price":"190,000","acq_type":"autoshow"},
    {"name":"Subaru BRZ","slug":"subaru-brz","manufacturer":"Subaru","year":2024,"class":"B","drivetrain":"RWD","power":"228 hp","weight":"1,280 kg","engine":"2.4L Naturally Aspirated Flat-4 (FA24)","speed":5.5,"handling":7.8,"accel":5.5,"launch":5.8,"braking":6.5,"offroad":4.0,"pi":620,"price":"30,000","acq_type":"autoshow"},
    {"name":"Toyota GR Yaris","slug":"toyota-gr-yaris","manufacturer":"Toyota","year":2024,"class":"A","drivetrain":"AWD","power":"268 hp","weight":"1,280 kg","engine":"1.6L Turbocharged Inline-3 (G16E-GTS)","speed":6.5,"handling":8.0,"accel":7.0,"launch":8.2,"braking":7.5,"offroad":6.5,"pi":710,"price":"40,000","acq_type":"autoshow"},
    {"name":"Toyota Supra MK4","slug":"toyota-supra-mk4","manufacturer":"Toyota","year":1998,"class":"A","drivetrain":"RWD","power":"320 hp","weight":"1,510 kg","engine":"3.0L Twin-Turbo Inline-6 (2JZ-GTE)","speed":7.8,"handling":7.2,"accel":7.5,"launch":6.5,"braking":7.0,"offroad":3.5,"pi":720,"price":"55,000","acq_type":"autoshow"},
    {"name":"Volkswagen Golf R","slug":"volkswagen-golf-r","manufacturer":"Volkswagen","year":2024,"class":"A","drivetrain":"AWD","power":"315 hp","weight":"1,550 kg","engine":"2.0L Turbocharged Inline-4 (EA888)","speed":7.0,"handling":7.8,"accel":7.2,"launch":8.5,"braking":7.8,"offroad":4.5,"pi":730,"price":"46,000","acq_type":"autoshow"},
]

# ============ 模板生成函数 ============

def rpick(pool, exclude=None):
    """随机从池中选，可选排除已用项"""
    if exclude:
        available = [x for x in pool if x not in exclude]
        if not available:
            available = pool
    else:
        available = pool
    return random.choice(available)

def gen_hero_text(car):
    """生成hero subtitle - 模拟真人评价"""
    styles = [
        f"{car['power']} and {car['weight']} make for an interesting power-to-weight ratio. This is the kind of car that makes you look for the long way home.",
        f"The spec sheet says {car['power']}, but the way it delivers that power is what you'll remember. {car['engine']} pushing {car['weight']} around — that math works out in your favor.",
        f"One of those cars where the numbers ({car['power']}, {car['weight']}) don't tell the full story. You need to drive it to get it.",
        f"The {car['engine']} is the star here. {car['power']} in a {car['weight']} package? Yeah, that'll wake you up in the morning.",
        f"Look, {car['power']} isn't the highest number in the game, but paired with that {car['weight']} curb weight, it feels faster than cars with 200 more horsepower.",
        f"I've spent way too many hours in this car and I'm not sorry about it. {car['power']}, {car['engine']}, and a chassis that talks to you.",
        f"If you're sleeping on this car because it 'only' has {car['power']}, you're making a mistake. This thing punches way above its weight class.",
        f"The combination of {car['engine']} and {car['drivetrain']} layout makes this one of the more unique driving experiences in FH6.",
    ]
    return random.choice(styles)

def gen_rating_note(attr, val):
    """生成评分备注"""
    base = rpick(RATING_NOTES_POOL[attr])
    return base

def gen_pros():
    selected = random.sample(PRO_CONS_POOL["pros"], random.randint(4, 6))
    return selected

def gen_cons():
    selected = random.sample(PRO_CONS_POOL["cons"], random.randint(4, 6))
    return selected

def gen_acquisition(car):
    price = car.get("price", "N/A")
    acq_type = car.get("acq_type", "autoshow")
    series = random.randint(3, 12)
    pts = random.choice([20, 25, 30, 35, 40])

    methods = []
    if acq_type == "autoshow":
        phrase = random.choice(ACQUISITION_PHRASES["Autoshow"]).format(price=price)
        methods.append(("Autoshow", phrase))
    else:
        methods.append(("Autoshow", f"Buy for {price} CR from the Autoshow. Always in stock, no seasonal nonsense."))

    # seasonal
    if random.random() > 0.3:
        phrase = random.choice(ACQUISITION_PHRASES["Seasonal"]).format(series=series, pts=pts)
        methods.append(("Seasonal", phrase))
    # wheelspin
    if random.random() > 0.4:
        phrase = random.choice(ACQUISITION_PHRASES["Wheelspin"])
        methods.append(("Wheelspin", phrase))

    return methods

def gen_best_events(car):
    """根据车辆属性生成赛事评级"""
    events = [
        ("Road Racing", car["class"]),
        ("Street Scene", car["class"]),
        ("Speed Zones", None),
        ("Speed Traps", None),
        ("Drift Zones", None),
        ("Dirt Racing", None),
    ]

    h = car["handling"]
    s = car["speed"]
    a = car["accel"]
    o = car["offroad"]
    drivetrain = car["drivetrain"]

    result = []
    for evt_name, evt_class in events:
        if evt_name == "Road Racing":
            if h >= 9.0: tier = "S-Tier"
            elif h >= 8.0: tier = random.choice(["A-Tier", "S-Tier"]) if h >= 8.5 else "A-Tier"
            elif h >= 7.0: tier = random.choice(["B-Tier", "A-Tier"])
            else: tier = random.choice(["C-Tier", "B-Tier"])
        elif evt_name == "Street Scene":
            if h >= 8.5 and a >= 8.0: tier = random.choice(["A-Tier", "S-Tier"])
            elif h >= 7.5: tier = "A-Tier"
            elif h >= 7.0: tier = "B-Tier"
            else: tier = "C-Tier"
        elif evt_name == "Speed Zones":
            if h >= 8.5 and s >= 8.5: tier = "S-Tier"
            elif h >= 7.5 and s >= 7.5: tier = random.choice(["A-Tier", "S-Tier"])
            elif h >= 7.0: tier = "B-Tier"
            else: tier = "C-Tier"
        elif evt_name == "Speed Traps":
            if s >= 9.0: tier = "S-Tier"
            elif s >= 8.0: tier = random.choice(["A-Tier", "S-Tier"]) if s >= 8.5 else "A-Tier"
            elif s >= 7.0: tier = "B-Tier"
            else: tier = "C-Tier"
        elif evt_name == "Drift Zones":
            if drivetrain == "RWD" and h >= 7.5: tier = random.choice(["A-Tier", "S-Tier"])
            elif drivetrain == "RWD": tier = "B-Tier"
            else: tier = random.choice(["C-Tier", "B-Tier"])
        elif evt_name == "Dirt Racing":
            if o >= 8.0: tier = "S-Tier"
            elif o >= 7.0: tier = "A-Tier"
            elif o >= 5.0: tier = "B-Tier"
            elif o >= 3.0: tier = "C-Tier"
            else: tier = "D-Tier"

        note = random.choice(BEST_EVENT_NOTES_POOL[tier])
        result.append((evt_name, tier, note))

    return result

def gen_tuning(car):
    """生成调校数据"""
    drivetrain = car["drivetrain"]
    h = car["handling"]
    s = car["speed"]

    tire_compound = "Race" if car["class"] in ["S1","S2"] else random.choice(["Sport","Race"])
    f_width = random.choice([245, 255, 265, 275, 285, 295, 305])
    r_width = f_width + random.choice([20, 30, 40])

    final_drive = round(random.uniform(2.8, 4.3), 2)
    diff_type = "Race LSD" if drivetrain in ["RWD","AWD"] else "Race Differential"

    f_spring = round(random.uniform(500, 900), 1)
    r_spring = round(f_spring * random.uniform(0.95, 1.15), 1)
    f_ride = round(random.uniform(2.8, 4.5), 1)
    r_ride = round(f_ride + random.uniform(0, 0.5), 1)
    f_arb = round(random.uniform(25, 36), 1)
    r_arb = round(f_arb + random.uniform(-2, 5), 1)
    f_camber = round(random.uniform(-3.0, -1.5), 1)
    r_camber = round(f_camber + random.uniform(0, 0.5), 1)

    brake_balance = random.randint(44, 52)
    brake_pressure = random.randint(105, 125)

    return {
        "tire_compound": tire_compound,
        "f_width": f_width,
        "r_width": r_width,
        "final_drive": final_drive,
        "diff": diff_type,
        "f_spring": f_spring,
        "r_spring": r_spring,
        "f_ride": f_ride,
        "r_ride": r_ride,
        "f_arb": f_arb,
        "r_arb": r_arb,
        "f_camber": f_camber,
        "r_camber": r_camber,
        "brake_balance": brake_balance,
        "brake_pressure": brake_pressure,
    }

def gen_similar_cars(car, all_cars):
    """从同级别同驱动方式中选相似车型"""
    pool = [c for c in all_cars if c["slug"] != car["slug"] and c["class"] == car["class"]]
    if len(pool) < 4:
        pool = [c for c in all_cars if c["slug"] != car["slug"]]
    selected = random.sample(pool, min(4, len(pool)))
    return selected

def generate_vehicle_html(car, all_cars):
    """生成单个车型页HTML"""
    slug = car["slug"]
    mfr = car["manufacturer"]
    name = car["name"]

    hero_text = gen_hero_text(car)
    pros = gen_pros()
    cons = gen_cons()
    acq = gen_acquisition(car)
    events = gen_best_events(car)
    tuning = gen_tuning(car)
    similar = gen_similar_cars(car, all_cars)

    specs = [
        ("Speed", car["speed"], gen_rating_note("Speed", car["speed"])),
        ("Handling", car["handling"], gen_rating_note("Handling", car["handling"])),
        ("Acceleration", car["accel"], gen_rating_note("Acceleration", car["accel"])),
        ("Launch", car["launch"], gen_rating_note("Launch", car["launch"])),
        ("Braking", car["braking"], gen_rating_note("Braking", car["braking"])),
        ("Off-Road", car["offroad"], gen_rating_note("Off-Road", car["offroad"])),
    ]
    pi_stock = car.get("pi", "N/A")
    if isinstance(pi_stock, str):
        pi_stock_note = "Mid-range for class"
    elif pi_stock >= 980:
        pi_stock_note = "Borderline X-class. One of the highest PI cars in the game"
    elif pi_stock >= 950:
        pi_stock_note = "Top-tier S2. Competitive in any lobby"
    elif pi_stock >= 900:
        pi_stock_note = "High S1 / low S2 territory. Solid for ranked"
    elif pi_stock >= 800:
        pi_stock_note = "Strong S1. Holds its own against anything in class"
    elif pi_stock >= 700:
        pi_stock_note = "Respectable A class. Punches above its PI in the right hands"
    else:
        pi_stock_note = "Decent for its class. Room to grow with upgrades"
    specs.append(("PI (Stock)", pi_stock, pi_stock_note))

    pros_html = "\n".join([f'        <li>{p}</li>' for p in pros])
    cons_html = "\n".join([f'        <li>{c}</li>' for c in cons])

    specs_html = "\n".join([
        f'    <tr><td>{label}</td><td>{val}</td><td>{note}</td></tr>'
        for label, val, note in specs
    ])

    tuning_html = f"""    <div class="tuning-card">
      <h3>Tires &amp; Rims</h3>
      <div class="kv-row"><span>Compound</span>{tuning['tire_compound']}</div>
      <div class="kv-row"><span>Front Width</span>{tuning['f_width']} mm</div>
      <div class="kv-row"><span>Rear Width</span>{tuning['r_width']} mm</div>
      <div class="kv-row"><span>Rim Size</span>{random.choice([18,19,20,21])} in</div>
    </div>
    <div class="tuning-card">
      <h3>Drivetrain</h3>
      <div class="kv-row"><span>Final Drive</span>{tuning['final_drive']}</div>
      <div class="kv-row"><span>Differential</span>{tuning['diff']}</div>
    </div>
    <div class="tuning-card">
      <h3>Suspension</h3>
      <div class="kv-row"><span>Springs</span>Race (F: {tuning['f_spring']}, R: {tuning['r_spring']})</div>
      <div class="kv-row"><span>Ride Height</span>F: {tuning['f_ride']}, R: {tuning['r_ride']}</div>
      <div class="kv-row"><span>Anti-Roll Bars</span>F: {tuning['f_arb']}, R: {tuning['r_arb']}</div>
      <div class="kv-row"><span>Camber</span>F: {tuning['f_camber']}°, R: {tuning['r_camber']}°</div>
    </div>
    <div class="tuning-card">
      <h3>Aero &amp; Brakes</h3>
      <div class="kv-row"><span>Front Aero</span>Race splitter</div>
      <div class="kv-row"><span>Rear Wing</span>Forza adjustable wing</div>
      <div class="kv-row"><span>Brake Balance</span>{tuning['brake_balance']}% front</div>
      <div class="kv-row"><span>Brake Pressure</span>{tuning['brake_pressure']}%</div>
    </div>"""

    acq_html = "\n".join([
        f'    <div class="info-card">\n      <div class="info-card-head">{title}</div>\n      <div class="info-card-body">\n        <p>{desc}</p>\n      </div>\n    </div>'
        for title, desc in acq
    ])

    events_html = "\n".join([
        f'    <tr><td>{name}</td><td class="hl">{tier}</td><td>{note}</td></tr>'
        for name, tier, note in events
    ])

    similar_html = "\n".join([
        f'    <a href="{s["slug"]}.html" class="related-card">\n      <h4>{s["name"]}</h4>\n      <p>{s["class"]} · {s["drivetrain"]} · {s["power"]}</p>\n    </a>'
        for s in similar
    ])

    related_guides = random.sample([
        ("tuning-guide.html", "Complete FH6 Tuning Guide", "Everything you need to know about tuning in FH6"),
        ("engine-swaps-guide.html", "Engine Swap Guide", "Which engine swaps are actually worth it"),
        ("money-farming.html", "Money Farming Guide", "How to afford the expensive stuff without grinding your life away"),
        ("auction-house-guide.html", "Auction House Guide", "Sniping, flipping, and finding deals"),
        ("drifting-tips.html", "Drifting Tips & Tricks", "Get better at drifting in 10 minutes"),
        ("drag-racing-tips.html", "Drag Racing Guide", "Tune for the strip, not the circuit"),
        ("festival-playlist.html", "Festival Playlist Guide", "How seasonal events and rewards work"),
        ("pr-stunts-guide.html", "PR Stunts Guide", "3-starring every Danger Sign, Speed Trap, and Speed Zone"),
        ("best-cars-by-race-type.html", "Best Cars by Race Type", "Which cars to use for every event category"),
        ("hidden-cars.html", "Hidden & Rare Cars", "All the cars you can't just buy from the Autoshow"),
    ], 3)

    guides_html = "\n".join([
        f'    <a href="../guides/{g[0]}" class="related-card">\n      <h4>{g[1]}</h4>\n      <p>{g[2]}</p>\n    </a>'
        for g in related_guides
    ])

    map_regions = [
        ("../map.html#coastal", "Coastal Highway", "Long straights, beach roads, speed traps everywhere"),
        ("../map.html#mountain", "Mountain Pass", "Tight switchbacks and the best drifting roads in FH6"),
        ("../map.html#urban", "Urban District", "Street racing central. Narrow roads, parking garages, rooftop circuits"),
        ("../map.html#desert", "Desert Basin", "Dunes, dry riverbeds, and the most brutal off-road events"),
        ("../map.html#forest", "Forest &amp; Lakes", "Dense woodland trails with beautiful lakefront roads"),
        ("../map.html#hub", "Festival Hub", "Central hub: garage, auction house, all customization shops"),
    ]
    selected_regions = random.sample(map_regions, 2)
    regions_html = "\n".join([
        f'    <a href="{r[0]}" class="related-card">\n      <h4>{r[1]}</h4>\n      <p>{r[2]}</p>\n    </a>'
        for r in selected_regions
    ])

    meta_desc = f"Forza Horizon 6 {name} — {car['power']}, {car['engine']}, {car['drivetrain']} — complete guide with specs, tuning setup, best events, and in-game review."
    if len(meta_desc) > 160:
        meta_desc = meta_desc[:157] + "..."

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="{meta_desc}">
  <title>{name} FH6 Guide — Specs, Tuning &amp; Review | FH6 Wiki</title>
  <link rel="icon" type="image/svg+xml" href="../images/favicon.svg">
  <link rel="stylesheet" href="../css/style.css">
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": "{name} — FH6 Complete Guide",
    "description": "{meta_desc}",
    "about": {{ "@type": "Thing", "name": "{name}" }},
    "datePublished": "2025-06-15",
    "author": {{ "@type": "Person", "name": "Alex Chen" }}
  }}
  </script>
  <meta property="og:title" content="{name} FH6 Guide — Specs, Tuning &amp; Review | FH6 Wiki">
  <meta property="og:description" content="{meta_desc}">
  <meta property="og:image" content="https://fh6wiki.com/images/vehicles/{slug}.jpg">
  <meta property="og:url" content="https://fh6wiki.com/vehicles/{slug}.html">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Alex Chen">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{name} FH6 Guide — Specs, Tuning &amp; Review | FH6 Wiki">
  <meta name="twitter:description" content="{meta_desc}">
  <meta name="twitter:image" content="https://fh6wiki.com/images/vehicles/{slug}.jpg">
  <!-- Google tag (gtag.js) -->
  <script defer src="../js/cookie-consent.js"></script>
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-3FCJB1YWCD"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', 'G-3FCJB1YWCD');
  </script>
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1316615621382189" crossorigin="anonymous"></script>
</head>
<body>
<nav>
  <a href="../index.html" class="logo">FH6<span>Wiki</span></a>
  <a href="../cars.html">Car List</a>
  <a href="../map.html">Map</a>
  <a href="../guides.html">Guides</a>
  <a href="../compare.html">FH5 vs FH6</a>
  <a href="../requirements.html">Requirements</a>
</nav>

<div class="content">
  <div class="breadcrumb">
    <a href="../index.html">Home</a> &rsaquo;
    <a href="../cars.html">Car List</a> &rsaquo;
    {mfr} &rsaquo; {name}
  </div>

  <div class="vehicle-hero">
    <div class="vehicle-hero-img"><img src="../images/vehicles/{slug}.jpg" alt="{name}" loading="lazy"></div>
    <div class="vehicle-hero-info">
      <h1>{name}</h1>
      <p class="subtitle">{hero_text}</p>
      <div class="vehicle-stat-grid">
        <div class="vehicle-stat"><div class="stat-val">{car["class"]}</div><div class="stat-label">Class</div></div>
        <div class="vehicle-stat"><div class="stat-val">{car["drivetrain"]}</div><div class="stat-label">Drivetrain</div></div>
        <div class="vehicle-stat"><div class="stat-val">{car["power"]}</div><div class="stat-label">Power</div></div>
        <div class="vehicle-stat"><div class="stat-val">{car["year"]}</div><div class="stat-label">Model Year</div></div>
        <div class="vehicle-stat"><div class="stat-val">{car["weight"]}</div><div class="stat-label">Weight</div></div>
        <div class="vehicle-stat"><div class="stat-val">{car["engine"]}</div><div class="stat-label">Engine</div></div>
      </div>
    </div>
  </div>

  <h2>Vehicle Specs</h2>
  <table>
    <tr><th>Spec</th><th>Value</th><th>Notes</th></tr>
{specs_html}
  </table>

  <h2>Pros &amp; Cons</h2>
  <div class="pro-con-grid">
    <div class="pro-con pros">
      <h3>Pros</h3>
      <ul>
{pros_html}
      </ul>
    </div>
    <div class="pro-con cons">
      <h3>Cons</h3>
      <ul>
{cons_html}
      </ul>
    </div>
  </div>

  <h2>Best Tuning Setup</h2>
  <div class="tuning-grid">
{tuning_html}
  </div>

  <h2>How to Get It</h2>
  <div class="info-card-grid">
{acq_html}
  </div>

  <h2>Best Events For This Car</h2>
  <table>
    <tr><th>Event Type</th><th>Rating</th><th>Notes</th></tr>
{events_html}
  </table>

  <h2>Related Guides</h2>
  <div class="related-grid">
{guides_html}
  </div>

  <h2>Map Locations Where This Car Excels</h2>
  <div class="related-grid">
{regions_html}
  </div>

  <h2>Similar Cars</h2>
  <div class="related-grid">
{similar_html}
  </div>

</div>

<footer>
  <p>FH6Wiki is a fan-made resource. Forza Horizon is a trademark of Microsoft. All car specs based on available information.</p>
  <p style="margin-top:8px;font-size:13px"><a href="../privacy-policy">Privacy Policy</a> | <a href="../terms-of-service">Terms of Service</a></p>
</footer>
</body>
</html>"""

    return html

# ============ 主流程 ============

def main():
    random.seed(42)  # 保证可复现但不让所有页面看起来一样

    vehicles_dir = os.path.join(BASE, "vehicles")
    os.makedirs(vehicles_dir, exist_ok=True)

    existing_27 = [
        "audi-r8-v10-plus", "bmw-m3-gtr", "bmw-m4-competition",
        "bugatti-chiron-super-sport", "bugatti-divo", "chevrolet-corvette-z06",
        "ferrari-296-gtb", "ferrari-f40-competizione", "ferrari-sf90-stradale",
        "ford-gt", "ford-mustang-dark-horse", "koenigsegg-jesko",
        "lamborghini-countach-lpi-800-4", "lamborghini-huracan-tecnica", "lamborghini-revuelto",
        "mclaren-f1", "mclaren-p1", "mclaren-senna",
        "nissan-gtr-nismo", "nissan-skyline-gtr-v-spec-ii",
        "porsche-911-gt3-rs", "porsche-918-spyder",
        "rimac-nevera", "subaru-impreza-22b-sti", "subaru-wrx-sti-s209",
        "toyota-gr-supra", "toyota-sprinter-trueno-gt-apex",
    ]

    existing_data = [
        {"slug": s, "name": s.replace("-", " ").title(), "class": "S1", "drivetrain": "RWD", "power": "500 hp"}
        for s in existing_27
    ]

    all_cars = NEW_CARS + existing_data

    print(f"Generating {len(NEW_CARS)} new vehicle pages...")
    generated = []

    for i, car in enumerate(NEW_CARS):
        slug = car["slug"]
        html = generate_vehicle_html(car, all_cars)
        filepath = os.path.join(vehicles_dir, f"{slug}.html")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)
        generated.append(slug)
        if (i + 1) % 10 == 0:
            print(f"  {i+1}/{len(NEW_CARS)} done...")

    print(f"\nDone! Generated {len(generated)} vehicle pages:")
    for s in generated:
        print(f"  vehicles/{s}.html")

    return generated

if __name__ == "__main__":
    main()
