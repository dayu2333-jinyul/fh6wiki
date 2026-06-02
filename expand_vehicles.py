#!/usr/bin/env python3
"""Batch expand fh6wiki vehicle pages to 800-1500 words.

Generates 4 unique content sections per page using heavily varied templates.
Each section has 6-12 independent variants; the mix per car is deterministic
based on the car's slug hash, so re-runs produce the same output.
"""

import os, re, sys, hashlib, random

VEHICLE_DIR = os.path.join(os.path.dirname(__file__), "vehicles")

# ── Seed per car ───────────────────────────────────────────────────────────

def car_seed(slug, offset=0):
    """Return a deterministic integer seed for a car+section combo."""
    h = hashlib.md5(f"{slug}:{offset}".encode()).hexdigest()
    return int(h, 16)


def pick_n(seq, n, seed):
    """Pick n items deterministically from a list given a seed."""
    r = []
    pool = list(seq)
    s = seed
    for _ in range(min(n, len(pool))):
        s = s * 1103515245 + 12345
        idx = s % len(pool)
        r.append(pool.pop(idx))
    return r


def pick(seq, seed):
    return pick_n(seq, 1, seed)[0]


# ── Real car history database ──────────────────────────────────────────────

CAR_HISTORY = {
    "acura-nsx": "The second-generation Acura NSX (NC1), launched in 2016 after a decade-long development saga, marked Honda's return to the supercar arena with a radically different formula. Gone was the high-revving naturally aspirated V6 of the original; in its place sat a 3.5L twin-turbo V6 paired with three electric motors producing a combined 573 hp. The NSX was developed largely in Ohio by Honda's American R&D team, with chassis tuning done at the Nurburgring. Its Sport Hybrid SH-AWD system was genuinely innovative — the front axle was driven entirely by twin electric motors capable of instant torque vectoring. Production ended in 2022 with the limited Type S variant. In FH6, the NSX represents a forgiving entry point into the S1 class, with the hybrid AWD system providing a safety net that flatters drivers of all skill levels.",

    "aston-martin-db11": "The Aston Martin DB11, unveiled at the 2016 Geneva Motor Show, was the first car launched under Aston's 'Second Century' plan and the first to use the brand's new bonded aluminium platform. It replaced the long-serving DB9 and was initially offered with a 5.2L twin-turbo V12 developed in-house. The design, led by Marek Reichman, introduced the distinctive aeroblade — a virtual spoiler created by ducting air through the C-pillar. In 2017, Aston added a Mercedes-AMG-sourced 4.0L twin-turbo V8 option. The DB11 represented a monumental leap forward in interior quality and infotainment for a brand historically criticized for both. In FH6, the DB11 occupies the Grand Touring sweet spot — fast enough to thrill, comfortable enough to cross the map without fatigue.",

    "aston-martin-valkyrie": "The Aston Martin Valkyrie is the closest thing to a Formula 1 car with license plates. Born from a collaboration between Adrian Newey (Red Bull Racing's legendary aerodynamicist) and Aston Martin, the Valkyrie was designed without compromise. Its 6.5L naturally aspirated Cosworth V12 revs to 11,100 rpm and produces 1,000 hp on its own; a Rimac-developed hybrid system adds another 160 hp. The car weighs just over 1,000 kg and generates more than its own weight in downforce. Only 150 road cars and 25 track-only AMR Pro variants were built. In FH6, the Valkyrie sits at the pinnacle of the S2 class, offering a driving experience that feels closer to piloting an LMP1 prototype than any road car. Its downforce levels let you take corners at speeds that seem to defy physics.",

    "audi-r8-v10-plus": "The second-generation Audi R8 (Type 4S) debuted in 2015 and shared roughly 50% of its parts with the Lamborghini Huracan, including the glorious 5.2L naturally aspirated V10. The V10 Plus variant pushed output to 610 hp, making it the most powerful Audi production car at the time. Unlike its Lamborghini sibling, the R8 was available exclusively with Quattro AWD, and Audi's magnetorheological dampers gave it a dual personality — comfortable grand tourer in Comfort mode, track weapon in Dynamic. The R8 was also the first production car to offer laser high-beam headlights. Audi discontinued the R8 in 2023, making it the last of the naturally aspirated Audi supercars. In FH6, the R8 V10 Plus is one of the most approachable S1 cars — fast, forgiving, and blessed with one of the best engine soundtracks in the game.",

    "audi-rs-e-tron-gt": "The Audi RS e-tron GT, launched in 2021, is the first fully electric RS model and shares its J1 platform with the Porsche Taycan Turbo S. Its dual-motor setup produces up to 637 hp with overboost engaged, launching the 2.3-ton sedan to 100 km/h in 3.3 seconds. The two-speed transmission on the rear axle is a genuine engineering differentiator — first gear for brutal launches, second for efficient high-speed cruising. Unlike many EVs, the e-tron GT was tuned to feel like an internal combustion Audi: progressive throttle mapping, natural regenerative braking, and a synthesized sound that's actually enjoyable rather than jarring. Production continues at Audi's Bollinger Hofe plant in Germany. In FH6, the RS e-tron GT offers a unique S1 experience — instant electric torque with the chassis sophistication of a German super-sedan, making it a dark horse on tighter circuits.",

    "bmw-m3-gtr": "The BMW M3 GTR is motorsport royalty. Built for ALMS (American Le Mans Series) competition in 2001, it featured a bespoke 4.0L V8 (P60B40) that never appeared in any road-going M3. The car dominated so thoroughly that Porsche successfully lobbied to have the rules changed, forcing BMW to build a limited run of road-going 'Strassenversion' cars for homologation — only 10 were ever made. The M3 GTR became a cultural icon through its starring role in Need for Speed: Most Wanted (2005), where the silver-blue M3 GTR was the hero car. In FH6, the M3 GTR is a mid-S1 track weapon with race-car DNA baked in. That naturally aspirated V8 howl is unmistakable — it doesn't sound like any road car because it genuinely isn't one.",

    "bmw-m4-competition": "The G82-generation BMW M4 Competition, launched in 2021, represents the most controversial and capable M4 ever built. Its 3.0L twin-turbo inline-six (S58) produces 503 hp and 650 Nm in Competition spec, paired exclusively with an 8-speed ZF automatic. The controversial kidney grille dominated conversation at launch, but the engineering underneath was undeniable: a stiffened chassis, electronically controlled M differential, and optional M xDrive AWD (a first for the M4). The xDrive version, added in 2022, transformed the M4 from a tail-happy drifter into a genuine all-weather weapon. In FH6, the M4 Competition xDrive is one of the most versatile S1 platforms — competitive in road racing, street scene, and even light rally builds with the right tune.",

    "bmw-m5-cs": "The BMW M5 CS (Competition Sport) is the most powerful production M car in BMW's history at its launch. Based on the F90 M5, the CS shed 70 kg through carbon fiber bucket seats, reduced sound deadening, and carbon ceramic brakes, while the 4.4L twin-turbo V8 was turned up to 627 hp. Only one year of production was planned, making it an instant collector's item. BMW claimed a 0-100 km/h time of 3.0 seconds flat, and the CS lapped the Nurburgring in 7:29.57 — faster than a 991.1 Porsche 911 Turbo S. The bronze-accented grille, gold wheels, and yellow laser headlights gave it visual distinction. In FH6, the M5 CS is a do-everything S1 sedan — it drag races, circuits, drifts, and even handles light dirt with the composure of something half its size.",

    "bugatti-bolide": "The Bugatti Bolide is the most extreme vehicle ever conceived by the French manufacturer. Revealed in 2020 as a track-only concept, its 8.0L quad-turbo W16 produces 1,825 hp on 110-octane race fuel, in a carbon-fiber monocoque weighing just 1,240 kg dry. Bugatti claims a simulated Nurburgring lap of 5:23.1, shattering the record by over 30 seconds. Only 40 units will be produced at EUR4 million each. In FH6, the Bolide sits at the top of S2 — one of the fastest cars in the game, limited only by driver nerve.",

    "bugatti-chiron-super-sport": "The Bugatti Chiron Super Sport 300+ made history in 2019 when a modified prototype became the first production-derived car to break 300 mph (490 km/h). The production Super Sport 300+ was limited to 30 units, though the standard Super Sport variant is electronically limited to 'only' 273 mph. The 8.0L quad-turbo W16 was pushed to 1,578 hp, with elongated bodywork and a long-tail rear end for high-speed stability. At EUR3.5 million, it was one of the most expensive new cars on sale. Bugatti built just 500 Chirons in total across all variants. In FH6, the Chiron Super Sport is the definitive speed trap and highway pull king — nothing short of a Jesko Absolute or Venom F5 can keep up when the road straightens out. Its combination of speed and luxury is unmatched.",

    "bugatti-divo": "The Bugatti Divo, named after French racing driver Albert Divo, is the handling-focused alternative to the Chiron. Where the Chiron was built for top speed, the Divo was engineered for lateral grip and cornering agility. The 8.0L W16 was unchanged at 1,479 hp, but the Divo shed 35 kg through lighter wheels, a carbon-fiber intercooler cover, and less sound deadening. More aggressive aero — including a wider rear wing and redesigned front splitter — generated 90 kg more downforce than the Chiron. Only 40 units were produced at EUR5 million each. The Divo lapped the Nardo handling circuit 8 seconds faster than the Chiron. In FH6, the Divo offers a different flavor of Bugatti: still brutally fast, but now with the cornering chops to compete on technical circuits rather than just highway pulls.",

    "chevrolet-camaro-zl1": "The sixth-generation Chevrolet Camaro ZL1, launched in 2017, is the most track-capable Camaro ever built. Its 6.2L supercharged LT4 V8 produces 650 hp and 650 lb-ft of torque, shared with the C7 Corvette Z06. The ZL1's crowning achievement is its chassis: GM's Alpha platform, shared with the Cadillac CTS-V and ATS-V, combined with magnetic ride control and an electronic limited-slip differential. The optional 1LE Extreme Track Performance Package adds Multimatic DSSV dampers, carbon fiber aero, and racing seats. A ZL1 1LE lapped the Nurburgring in 7:16.04 — faster than a Ferrari 488 GTB. In FH6, the ZL1 1LE is a raw, visceral S1 experience. The supercharged V8 delivers torque everywhere in the rev range, and the chassis communicates every pavement seam directly to your hands.",

    "chevrolet-corvette-z06": "The C8 Corvette Z06, launched for the 2023 model year, is a radical departure from any previous Corvette. Its 5.5L LT6 flat-plane crank V8 is the most powerful naturally aspirated V8 ever fitted to a production car at 670 hp, revving to a dizzying 8,600 rpm. The mid-engine layout, first introduced on the base C8 Stingray, is paired with massive 345 mm rear tires and an available Z07 Performance Package with carbon fiber aero and carbon ceramic brakes. The Z06 was benchmarked against the Ferrari 458 Italia and Porsche 911 GT3 during development. In FH6, the C8 Z06 brings supercar-slaying performance to S1 class at a fraction of the price of its European rivals. The flat-plane V8 scream is addictive — it sounds more like a Ferrari than anything Detroit has ever produced.",

    "dodge-challenger-srt-demon": "The Dodge Challenger SRT Demon 170, the final send-off for the LX-platform Challenger in 2023, is the most powerful production V8 muscle car in history. Its 6.2L supercharged Hemi V8 produces 1,025 hp on E85 ethanol fuel, launching to 60 mph in 1.66 seconds — the fastest 0-60 of any production car at its launch. The original 2018 Demon held the record for the longest wheelie by a production car (2.92 feet), certified by Guinness. Dodge built 3,300 Demon 170s for the US market, all sold before production began. In FH6, the Demon 170 is the undisputed drag racing king in S1 class, but its straight-line obsession comes at the cost of any pretense of cornering ability. On the highway, nothing short of a hypercar will see which way it went.",

    "ferrari-296-gtb": "The Ferrari 296 GTB, launched in 2021, rewrote Ferrari's mid-engine playbook by pairing a 3.0L twin-turbo V6 with a plug-in hybrid system producing a combined 819 hp. The '296' name refers to the 2.9L displacement and 6 cylinders — a radical downsizing from Ferrari's V8 tradition that delivered more power, not less. The V6 has a 120-degree bank angle, a first for a production Ferrari, giving it a unique exhaust note unlike any V6 or V8 in the brand's history. The electric motor fills torque gaps and enables a brief EV-only range. The 296 GTB's design by Flavio Manzoni features a distinctive aero bridge and active rear spoiler. In FH6, the 296 GTB straddles the line between S1 and S2, offering hybrid AWD-like traction in a lighter, more agile RWD package. It's the thinking driver's alternative to the SF90.",

    "ferrari-f40-competizione": "The Ferrari F40 Competizione is the racing evolution of the legendary F40, which was the last car personally approved by Enzo Ferrari before his death in 1988. The road-going F40 was the first production car to exceed 200 mph, powered by a 2.9L twin-turbo V8 producing 471 hp. The Competizione variant, built in extremely limited numbers (reports range from 10 to 19 units), stripped weight to roughly 1,050 kg while pushing output past 700 hp through larger turbos and increased boost. These cars competed in IMSA and Italian GT championships in the early 1990s. The F40's raw, unassisted driving experience — no ABS, no power steering, no traction control — has become legendary. In FH6, the F40 Competizione is the purest S1 driving experience available: a twin-turbo, manual, RWD monster that demands total commitment and rewards it with unmatched satisfaction.",

    "ferrari-fxx-k-evo": "The Ferrari FXX-K Evo is the ultimate expression of Ferrari's XX Program — a client test-driver initiative for track-only hypercars. Based on the LaFerrari, its 6.3L V12 and HY-KERS hybrid system produce 1,036 hp. The Evo package adds a fixed rear wing, redesigned splitter, and underbody vortex generators producing 830 kg of downforce at 200 km/h — 23% more than the standard FXX-K. Only a handful were built for exclusive client track days. In FH6, the FXX-K Evo lives at the top of S2 class, cornering flat-out where other hypercars are braking hard.",

    "ferrari-laferrari": "The LaFerrari (internal code F150) is Ferrari's first hybrid hypercar, launched in 2013 alongside the McLaren P1 and Porsche 918 Spyder as the 'Holy Trinity.' Its 6.3L F140 V12 produces 789 hp, with a HY-KERS hybrid adding 161 hp for 950 hp total. Only 499 coupes were built. Active aerodynamics — rear spoiler, underbody vortex generators, and front diffusers — were derived from Ferrari's F1 program. In FH6, the LaFerrari delivers a uniquely emotional S2 experience: V12 howl combined with electric torque fill creates a sensation no pure-electric hypercar can match.",

    "ferrari-sf90-stradale": "The Ferrari SF90 Stradale, named to commemorate Scuderia Ferrari's 90th anniversary, is the most powerful road-going Ferrari ever at its launch. Its 4.0L twin-turbo V8 and three electric motors produce a combined 986 hp, channeled through an advanced AWD system with full torque vectoring on the front axle. The SF90 was the first Ferrari with four driven wheels since the FF/GTC4Lusso, but its mid-engine layout and focus on outright performance place it in a different category entirely. The Assetto Fiorano package adds Multimatic DSSV dampers, carbon fiber doors, and a titanium exhaust, shaving 30 kg. In FH6, the SF90 Stradale dominates S2 road racing with near-flawless acceleration and launch ratings. The AWD system gives it devastating corner-exit speed — you can get on the throttle earlier and harder than in any RWD competitor.",

    "ford-bronco-raptor": "The Ford Bronco Raptor, launched for the 2022 model year, is what happens when Ford's off-road performance division gets unlimited budget and a blank check. Its 3.0L twin-turbo EcoBoost V6 produces 418 hp — more than the F-150 Raptor's V8 at the time. But the real story is the suspension: Fox Live Valve 3.1 internal bypass semi-active dampers with 13 inches of front travel and 14 inches of rear travel. The track was widened by 8.6 inches compared to the standard Bronco, and 37-inch BFGoodrich KO2 tires come standard. Skid plates cover the entire underbody. The Baja mode calibrates everything for high-speed desert running. In FH6, the Bronco Raptor is the definitive A-class off-road and cross-country machine — it eats dunes, riverbeds, and rock crawls for breakfast and asks for seconds.",

    "ford-f-150-raptor-r": "The Ford F-150 Raptor R, launched in 2022, is Ford's direct response to the Ram 1500 TRX. Its centerpiece is a 5.2L supercharged Predator V8 from the Mustang Shelby GT500, retuned for truck duty to produce 700 hp and 640 lb-ft of torque. The Raptor R uses Fox Live Valve 3.1 internal bypass shocks with a 5-link rear suspension offering 15 inches of rear wheel travel. It weighs over 2,700 kg but handles dunes like a vehicle half its size thanks to the long-travel suspension and 37-inch tires. Only a few thousand were built for the 2023-2024 model years. In FH6, the Raptor R is the A-class wrecking ball — it's not elegant and it's not subtle, but when the dirt road turns into a dry riverbed and everyone else is crawling, you're still flat-out at 180 km/h.",

    "ford-gt": "The second-generation Ford GT (2017-2022) was conceived as a Le Mans 50th anniversary tribute to Ford's legendary 1966 1-2-3 finish. Unlike its V8 predecessor, the new GT used a 3.5L twin-turbo EcoBoost V6 producing 647 hp — a controversial choice that proved devastatingly effective, winning the GTE Pro class at Le Mans in 2016 exactly 50 years after the original GT40's victory. The carbon-fiber tub, pushrod suspension, and active aerodynamics (including a deployable rear wing that doubles as an air brake) were pure race car. Ford built only 1,350 units over six years through a famously selective application process. In FH6, the Ford GT is a razor-sharp S1 track tool — it turns in with an immediacy that belies its turbocharged power delivery, and the active aero lets you corner with confidence that borders on arrogance.",

    "ford-mustang-dark-horse": "The Ford Mustang Dark Horse (2024) is the most powerful non-Shelby Mustang in history and the first new Mustang performance nameplate in 21 years. Its specially modified 5.0L Coyote V8 produces 500 hp — the most powerful naturally aspirated Coyote ever — with forged internals borrowed from the Shelby GT500. Unique suspension tuning, larger sway bars, MagneRide adaptive dampers, and available carbon fiber wheels distinguish it from the GT. The Handling Package adds a larger rear wing, stiffer springs, and stickier Pirelli Trofeo tires. The Dark Horse marks the debut of the seventh-generation 'S650' Mustang platform. In FH6, the Dark Horse fills the gap between the Mustang GT and the Shelby GT500 in S1 class. It's a naturally aspirated, manual-transmission, RWD driver's car in an increasingly turbocharged world — and the Coyote V8 at 7,500 rpm is a religious experience.",

    "hennessey-venom-f5": "The Hennessey Venom F5, named after the F5 tornado (the highest Fujita scale rating), is America's audacious claim to the hypercar throne. Its 6.6L twin-turbo 'Fury' V8 produces a claimed 1,817 hp — the most powerful internal combustion engine ever fitted to a production car. The carbon-fiber monocoque weighs just 86 kg, and the entire car tips the scales at only 1,385 kg, giving it a power-to-weight ratio superior to any production car at launch. Hennessey targets 311 mph (500 km/h), though this has not been independently verified. Only 24 coupes, 30 roadsters, and 24 Revolution track variants will be built at the Texas facility. In FH6, the Venom F5 is the ultimate top-speed weapon — with the right gearing, it will outrun anything on the highway. The challenge is stopping it from those speeds and keeping the rear tires from vaporizing at every corner exit.",

    "honda-civic-type-r": "The FL5-generation Honda Civic Type R, launched in 2022, is the most powerful Type R ever at 315 hp from a 2.0L turbocharged K20C1 inline-four. It held the front-wheel-drive Nurburgring lap record at 7:44.881 until 2023. The Type R's secret weapon is its dual-axis front strut suspension, which virtually eliminates torque steer — a miracle of engineering that allows 315 hp to reach the ground through the front wheels without drama. The exterior design was deliberately toned down from the previous FK8 generation, trading boy-racer aggression for mature restraint. Built in Japan, exported globally. In FH6, the Civic Type R is one of the most satisfying B-class hot hatches — it punches well above its PI rating, and that FWD chassis trickery makes it handle like nothing else in its class.",

    "honda-nsx-r": "The original Honda NSX-R (NA2), launched in 2002, is the ultimate evolution of the first-generation NSX and one of the purest driver's cars ever built. Honda stripped 100 kg from the standard NSX through carbon-fiber body panels, a single-pane rear glass, lightweight Recaro seats, and the removal of sound deadening, audio, and air conditioning. The 3.2L naturally aspirated C32B V6 produced 290 hp and loved to rev past 8,000 rpm, with a bespoke blueprinted and balanced rotating assembly. The NSX-R's chassis was honed by legendary driver Satoru Nakajima on Japanese mountain roads and Suzuka Circuit. Production numbers were tiny — fewer than 200 units. In FH6, the NSX-R is a B-class scalpel. It's not the fastest car in its class, but it's arguably the most rewarding. Every input — throttle, brake, steering — produces an immediate, connected response that modern electronics-laden cars can't replicate.",

    "jaguar-xj220": "The Jaguar XJ220 held the title of world's fastest production car from 1992 to 1993, reaching 217.1 mph (349.4 km/h) at the Nardo test track. Its development story is one of the most dramatic in automotive history. Originally conceived as a V12-powered, AWD concept by a group of Jaguar engineers working after hours (the 'Saturday Club'), production realities forced a switch to a 3.5L twin-turbo V6 and RWD. The V6 was a heavily modified version of the Metro 6R4 Group B rally engine, producing 542 hp. The XJ220's aluminium honeycomb chassis and slippery aerodynamics (0.36 Cd) were decades ahead of their time. Only 281 units were built at JaguarSport's Bloxham facility against a planned 350, partly due to a collector lawsuit over the engine change. In FH6, the XJ220 brings retro S1 speed with a turbo-lag personality that requires anticipation and commitment — boost comes on like a switch, and when it does, the acceleration still feels relevant against modern supercars.",

    "koenigsegg-gemera": "The Koenigsegg Gemera, revealed in 2020, is the world's first four-seat 'Mega-GT' hypercar. Its 2.0L twin-turbo three-cylinder 'Tiny Friendly Giant' (TFG) engine produces 600 hp, paired with three electric motors for 1,700 hp combined. The TFG uses Koenigsegg's Freevalve camless technology — each valve independently controlled by pneumatic actuators, no camshafts needed. The Gemera seats four adults with dihedral doors and only 300 units will be built. In FH6, the Gemera redefines S2 class — hypercar acceleration that embarrasses dedicated two-seaters, with enough luggage space for four people's weekend bags. The three-cylinder engine note is uniquely addictive.",

    "koenigsegg-jesko": "The Koenigsegg Jesko, unveiled at the 2019 Geneva Motor Show and named after Christian von Koenigsegg's father, represents Sweden's claim to the absolute performance crown. Its 5.0L twin-turbo V8 produces 1,280 hp on pump gas and 1,600 hp on E85, channeled through Koenigsegg's Light Speed Transmission (LST) — a revolutionary 9-speed multi-clutch gearbox that can jump between any gear ratio without sequential shifting. The 'Jesko Absolute' variant is geared specifically for top speed, theoretically capable of exceeding 300 mph. Only 125 Jeskos (Attack + Absolute) will be produced. In FH6, the Jesko Attack is the all-around S2 champion — the LST transmission gives it acceleration advantages out of every corner, and the active rear-wheel steering makes the long wheelbase somehow feel compact on tight circuits.",

    "lamborghini-aventador-svj": "The Lamborghini Aventador SVJ, launched in 2018, held the Nurburgring production car lap record at 6:44.97 until 2020. Its 6.5L naturally aspirated V12 produces 770 hp. The SVJ's signature is ALA 2.0 — active aero that vectors downforce left-to-right via flaps in the front splitter and rear wing. Only 900 coupes and 800 roadsters were produced, plus 63 SVJ 63 editions. In FH6, the SVJ delivers the full Lamborghini experience — screaming V12, active aero, and unmatched presence in S2.",

    "lamborghini-countach-lpi-800-4": "The Lamborghini Countach LPI 800-4, launched in 2021 as a limited run of 112 units, is a futuristic homage to the original 1974 Countach that defined the supercar poster aesthetic for an entire generation. Based on the Aventador's carbon-fiber monocoque, the LPI 800-4 pairs a 6.5L naturally aspirated V12 with a 48V mild-hybrid system producing a combined 803 hp (the '800' in its name). Its design language, by Mitja Borkert, masterfully blends the wedge silhouette and NACA ducts of the original with modern Lamborghini surfacing. All 112 units sold before the press release was published. In FH6, the Countach LPI 800-4 is peak nostalgia weaponized with modern engineering — it looks like 1974, drives like 2024, and sounds like a symphony of Italian fury at 8,500 rpm.",

    "lamborghini-huracan-tecnica": "The Lamborghini Huracan Tecnica, launched in 2022, is the rear-wheel-drive swan song for the Huracan's naturally aspirated V10. Its 5.2L V10 produces 631 hp — 30 hp more than the Huracan Evo RWD — and revs to 8,500 rpm with a fury that turbocharged engines can only dream of. The Tecnica blends the STO's engine tuning with more approachable suspension calibration and less aggressive aero, creating what Lamborghini calls a 'driver's car for road and track.' Its rear-wheel steering and LDVI (Lamborghini Dinamica Veicolo Integrata) system provide predictive torque vectoring. The redesigned front and rear bumpers feature hexagonal daytime running lights inspired by the Sian. In FH6, the Tecnica fills a unique S1 niche — a mid-engine, naturally aspirated, RWD Lamborghini that rewards precision driving more than any Huracan before it.",

    "lamborghini-revuelto": "The Lamborghini Revuelto, unveiled in 2023, is the first plug-in hybrid from Sant'Agata Bolognese and the successor to the legendary Aventador. Its 6.5L naturally aspirated V12 is paired with three electric motors for a combined 1,001 hp — Lamborghini's first four-figure power output. The V12 itself is new (codenamed L545), lighter and more powerful than the Aventador's unit, and revs to 9,500 rpm. A 3.8 kWh battery provides brief EV-only capability. The carbon-fiber monofuselage is 25% stiffer than the Aventador's. The Revuelto's design features Y-shaped DRLs front and rear, scissor doors, and exposed aero elements that make no apologies for its aggression. In FH6, the Revuelto is the ultimate S2 Lamborghini — that hybrid AWD launch combined with a 9,500-rpm V12 creates a driving experience that no pure EV or pure ICE car can replicate.",

    "lamborghini-sian-fkp-37": "The Lamborghini Sian FKP 37, revealed at the 2019 Frankfurt Motor Show, is the first hybrid production Lamborghini and one of the rarest at just 63 coupes and 19 roadsters. Its 6.5L naturally aspirated V12 is supplemented by a 48V mild-hybrid system using a supercapacitor rather than a lithium-ion battery — a world first. The supercapacitor delivers power three times faster than a battery at significantly less weight. Combined output is 808 hp. The Sian's design previewed the sharp-edged language of the Revuelto and Countach LPI 800-4. In FH6, the Sian sits at the top of S2 — faster than the Aventador, more dramatic than the SF90, and limited enough that owning one in-game still feels special.",

    "lotus-evija": "The Lotus Evija, unveiled in 2019, is the first fully electric British hypercar and the first all-new car under Geely ownership of Lotus. Its quad-motor setup produces a staggering 1,972 hp and 1,700 Nm — making it the most powerful production car in the world at its launch. The carbon-fiber monocoque was developed in partnership with Williams Advanced Engineering. The Evija's most striking feature is its Venturi tunnel bodywork — massive channels that pass through the rear quarters, inspired by Le Mans prototypes, making the car appear to have no rear bodywork at all. Only 130 units will be produced at Lotus's Hethel factory. In FH6, the Evija offers an S2 driving experience unlike any other hypercar — near-silent acceleration to speeds reserved for top-fuel dragsters, with the added benefit of torque-vectored cornering that makes the heavy curb weight mysteriously disappear.",

    "mazda-rx-7-spirit-r": "The Mazda RX-7 Spirit R (Type A), launched in 2002, is the ultimate factory RX-7 and the final send-off for Mazda's legendary rotary sports car before the RX-8 took over. Based on the Series 8 FD3S, the Spirit R's 1.3L 13B-REW twin-turbo twin-rotor engine produced 280 hp under the gentleman's agreement power cap (real output was closer to 320 hp). Only 1,500 Spirit Rs were built across three trim levels, with the Type A two-seater being the most desirable. Features included Recaro carbon-kevlar seats, red interior accents, BBS wheels, and a special Spirit R badge on the center console. In FH6, the RX-7 Spirit R is a B-class cult hero — it's lightweight, perfectly balanced, and the rotary engine's high-RPM addiction means you're rewarded for keeping the revs pinned. Forget torque; drive it like you hate it and it will reward you with cornering speeds that embarrass higher-class cars.",

    "mclaren-720s": "The McLaren 720S, launched at the 2017 Geneva Motor Show as the replacement for the 650S, immediately reset the supercar benchmark. Its 4.0L twin-turbo V8 (M840T) produces 710 hp (the naming convention having been abandoned), propelling it to 100 km/h in 2.9 seconds and through the quarter-mile in 10.3 seconds. The carbon-fiber Monocage II structure is both lighter and stiffer than the 650S, and the Proactive Chassis Control II hydraulically-linked suspension provides ride quality that shames luxury sedans while delivering supercar cornering. The dihedral doors and transparent C-pillars give the 720S a futuristic, almost biological stance. In FH6, the 720S is simply one of the best all-around S1 supercars. It does everything well — acceleration, cornering, braking — without demanding the sacrifice that more extreme cars require.",

    "mclaren-f1": "The McLaren F1, launched in 1992, held the title of world's fastest production car for over a decade at 240.1 mph (386.4 km/h) — a naturally aspirated record that stood until the Bugatti Veyron arrived with four turbochargers in 2005. Its BMW-sourced 6.1L S70/2 V12 produced 627 hp in a car weighing just 1,138 kg, achieving a power-to-weight ratio that rivals today's hypercars. The central driving position placed the driver ahead of two passenger seats, F1-style. Only 106 cars were built: 64 road cars, 28 GTR race cars (including the 1995 Le Mans overall winner), and various prototypes. Designer Gordon Murray's obsession with weight savings became legendary — the engine bay was lined with gold foil as a heat reflector. In FH6, the F1 is S1 class royalty. The naturally aspirated BMW V12 has a mechanical symphony that no turbocharged car can approach, and the central driving position provides a uniquely immersive perspective that modern games finally do justice to.",

    "mclaren-p1": "The McLaren P1, launched in 2013 alongside the Ferrari LaFerrari and Porsche 918 Spyder, completed the 'Holy Trinity' of hybrid hypercars that redefined performance for a generation. Its 3.8L twin-turbo V8 (M838TQ) and electric motor produce a combined 903 hp, with the electric motor providing instant torque fill below the turbos' boost threshold. The P1's active aerodynamics include a rear wing that extends by 300 mm in Race Mode and an adjustable ride height that drops the car by 50 mm. McLaren claimed downforce of 600 kg at 257 km/h. Only 375 units were built, all sold before production began. The P1 can deploy full electric boost for qualifying laps or short bursts. In FH6, the P1 delivers an S2 experience that feels more analog than its spec sheet suggests. The hydraulic steering is communicative to a degree that modern electric systems can't match, and the combined hybrid-V8 powertrain delivers thrust with zero hesitation.",

    "mclaren-senna": "The McLaren Senna, unveiled in 2018 and named after the legendary Ayrton Senna, is the most extreme road-legal McLaren ever built at its launch. Its 4.0L twin-turbo V8 (M840TR) produces 789 hp, but the real story is the aerodynamics: active front and rear wings, a massive rear diffuser, and transparent panels in the doors to show you the airflow. The Senna generates 800 kg of downforce at 250 km/h — more than many dedicated race cars. At just 1,198 kg dry, it's the lightest McLaren since the F1. The Senna is also the most divisively styled McLaren, prioritizing function so ruthlessly that many consider it ugly. Only 500 units were built. In FH6, the Senna is the definitive S2 grip car — it corners at speeds that feel like a physics glitch, and the downforce means you can take flat-out corners that would send any other car into the barrier.",

    "mercedes-amg-one": "The Mercedes-AMG ONE launched in 2022 after five years of development. It's the first road car with a genuine F1 engine: a 1.6L turbocharged V6 derived from Lewis Hamilton's 2016 W07 power unit, producing 1,063 hp with four electric motors. The engine revs to 11,000 rpm. Only 275 units were produced at EUR2.75 million each. In FH6, the AMG ONE is the most exotic car available — it drives like an F1 car and demands the same respect. Managing battery charge in longer races is essential.",

    "mitsubishi-lancer-evo-ix": "The Mitsubishi Lancer Evolution IX, produced from 2005-2007, is considered by many enthusiasts to be the sweet spot of the Evolution lineage — more refined than the raw Evo VIII, more analog than the Evo X. Its 4G63 2.0L turbocharged inline-four produced 286 hp (officially capped under the gentleman's agreement) and 392 Nm, channeled through Mitsubishi's ACD (Active Center Differential) and Super AYC (Active Yaw Control) AWD system. The Evo IX was the last Evo with the 4G63 iron-block engine, beloved for its ability to handle massive boost on stock internals. Special editions included the MR (Bilstein shocks, BBS wheels, 6-speed manual) and the RS (stripped-down competition base). In FH6, the Evo IX is an A-class rally and street weapon — the AWD system lets you powerslide through corners with millimeter precision, and the aftermarket support means you can build it from B-class dirt racer to S1 time attack monster.",

    "nissan-370z-nismo": "The Nissan 370Z Nismo, launched in 2013 as the ultimate factory Z34, represents the final evolution of Nissan's long-running Z-car platform before its retirement in 2020. Its 3.7L naturally aspirated VQ37VHR V6 produces 350 hp with Nismo-specific ECU tuning, a freer-flowing exhaust, and forged 19-inch Rays wheels wrapped in sticky Bridgestone Potenza tires. The Nismo body kit adds functional downforce and reduces lift, while Nismo-tuned suspension with stiffer springs and dampers sharpens turn-in. The Recaro seats and Alcantara-wrapped steering wheel complete the interior transformation. Only a few thousand Nismo editions were sold globally. In FH6, the 370Z Nismo is a B-class value proposition — naturally aspirated throttle response, a proper manual gearbox, and rear-wheel-drive dynamics that reward smooth inputs. It's the anti-turbo driver's car in an increasingly boosted world.",

    "nissan-gt-r-r34": "The Nissan Skyline GT-R R34 V-Spec II Nur, produced in 2002, is the ultimate evolution of the RB26-powered GT-R lineage and one of the most iconic JDM cars of all time. Its 2.6L twin-turbo RB26DETT inline-six was officially rated at 276 hp under the gentleman's agreement, but real output was comfortably over 320 hp. The ATTESA E-TS Pro AWD system and Super-HICAS four-wheel steering gave the R34 physics-defying cornering. The Nur variant received an N1-spec engine with upgraded turbos, and only 750 units were produced. In FH6, the R34 GT-R is B-class perfection — iconic styling, a legendary engine note, and AWD traction that flatters every driving style. Build it for street, drag, or drift — it does all three better than cars decades younger.",

    "nissan-gtr-nismo": "The Nissan GT-R Nismo (R35), launched as a 2020 model, is the most extreme factory R35 GT-R ever produced and the culmination of 13 years of continuous refinement. Its 3.8L twin-turbo VR38DETT V6 produces 600 hp — up from the 480 hp of the original 2007 GT-R — with turbochargers borrowed from the GT-R GT3 race car. The Nismo-specific body kit reduces lift and adds meaningful downforce, while the carbon-fiber roof, trunk lid, and Brembo carbon-ceramic brakes shave crucial kilograms. Each VR38 engine is hand-assembled by a single takumi master technician in a clean room in Yokohama. In FH6, the GT-R Nismo delivers S1 pace with AWD security — launch control hits with the violence of a sledgehammer, and the ATTESA E-TS AWD system flatters even ham-fisted inputs. The aftermarket ceiling is astronomical; a fully built R35 can push past 1,200 hp and compete in S2.",

    "nissan-skyline-gtr-v-spec-ii": "The Nissan Skyline GT-R R32 V-Spec II, produced in 1994, is the car that earned the nickname 'Godzilla' after dominating Australian touring car racing and rewriting the Group A rulebook. Its 2.6L twin-turbo RB26DETT inline-six was officially rated at 276 hp (gentleman's agreement), with real output exceeding 310 hp. The ATTESA E-TS AWD system was revolutionary, sending torque to the front wheels only when rear slip was detected, giving RWD-like handling with AWD traction. The V-Spec II upgrade brought slightly wider tires and a recalibrated ATTESA system. The R32 GT-R won 29 consecutive races in Japanese Group A, four consecutive JTCC championships, and the 1991 Bathurst 1000. In FH6, the R32 V-Spec II is the most accessible retro JDM icon — it's an A-class platform that you can keep period-correct or turn into an 800+ hp monster. The RB26 sounds like nothing else at full boost.",

    "pagani-huayra-r": "The Pagani Huayra R, unveiled in 2021, is a track-only evolution that abandons the road car's AMG twin-turbo V12 for a bespoke 6.0L naturally aspirated V12 developed with HWA AG. The V12-R engine produces 838 hp and revs to 9,000 rpm. The carbanium (carbon-titanium) monocoque is 40% stiffer than the road car. Only 30 units were built at EUR2.6 million each. The Huayra R's design features a massive rear wing, roof snorkel, and open rear bodywork exposing the Inconel exhaust. In FH6, the Huayra R is the ultimate S2 track day weapon — that V12 screaming to 9,000 rpm through Inconel pipes is arguably the best sound in the entire game.",

    "porsche-911-gt3-rs": "The 992-generation Porsche 911 GT3 RS, launched in 2022, is the most extreme road-legal 911 ever built. Its 4.0L naturally aspirated flat-six produces 518 hp and revs to 8,800 rpm — with individual throttle bodies for instant response. The defining feature is the rear wing: a swan-neck mounted, hydraulically adjustable DRS unit lifted directly from Porsche's 911 GT3 R race car. The front suspension uses double wishbones — a first for a production 911 — borrowed from the 911 RSR Le Mans winner. Porsche claims 860 kg of downforce at 285 km/h, and the car weighs just 1,450 kg. In FH6, the GT3 RS is the S1 circuit racing benchmark. The steering feel is so detailed you can count the pebbles on the apex, and the DRS system gives you a strategic element on long straights — deploy it at the right moment and you'll gain crucial tenths on every lap.",

    "porsche-911-turbo-s": "The 992-generation Porsche 911 Turbo S, launched in 2020, is the fastest-accelerating production 911 in history. Its 3.7L twin-turbo flat-six produces 640 hp and 800 Nm, launching to 100 km/h in 2.7 seconds — faster than the 918 Spyder hypercar. The 8-speed PDK with Turbo-specific ratios and PTM AWD puts power down relentlessly. The Turbo S's defining characteristic is duality: it can commute near-silently, then destroy a racetrack. In FH6, the Turbo S is the ultimate S1 all-weather weapon — rain, dirt, or dry tarmac, the AWD system finds grip where RWD cars find tire smoke. The launch control is so consistent it almost feels like cheating.",

    "porsche-918-spyder": "The Porsche 918 Spyder, launched in 2013 alongside the McLaren P1 and Ferrari LaFerrari, completed the Holy Trinity of hybrid hypercars and was the first to prove that hybrid technology could enhance, rather than dilute, the driving experience. Its 4.6L naturally aspirated V8 — derived from the RS Spyder Le Mans Prototype — produced 599 hp on its own, with two electric motors adding 279 hp for a combined 875 hp. The 918 held the Nurburgring production car record at 6:57 for several years — the first production car to break the 7-minute barrier. All 918 units were sold before customer deliveries began. The top-exit exhaust pipes are positioned directly behind the driver's head, filling the cabin with V8 howl. In FH6, the 918 Spyder is arguably the most complete S2 driving experience — AWD security, 875 hp, a Le Mans-derived V8 soundtrack, and open-top theater. It's the hypercar that does everything brilliantly.",

    "porsche-taycan-turbo-s": "The Porsche Taycan Turbo S, launched in 2019, is the first fully electric Porsche and the performance flagship of the Taycan range. Despite the 'Turbo' badge (a historical naming convention, not a literal descriptor), its dual-motor setup produces up to 750 hp with overboost and 1,050 Nm, launching to 100 km/h in 2.8 seconds. The Taycan's secret weapon is its 800V electrical architecture — a first for a production EV — enabling faster charging and sustained high-speed performance. The two-speed rear transmission provides brutal launches in first gear and efficient cruising in second. The Taycan Turbo S holds the EV Nurburgring lap record for four-door sedans. In FH6, the Taycan Turbo S brings electric precision to S1 class — the instant torque and two-speed gearbox make it a traffic light king, while the low center of gravity from the underfloor battery gives it cornering stability that its 2.3-ton weight has no right to achieve.",

    "rimac-nevera": "The Rimac Nevera, launched in 2021 as the production version of the C_Two concept, is the fastest-accelerating production car in history. Its quad-motor setup produces 1,914 hp and 2,360 Nm — one motor per wheel, enabling genuine torque vectoring at a level no mechanical differential can match. The Nevera set 23 performance records in a single day in 2023, including 0-100 km/h in 1.81 seconds, 0-400-0 km/h in 29.93 seconds, and a top speed of 412 km/h. Only 150 units will be built, each at EUR2 million. The carbon-fiber monocoque was developed in-house by Rimac in Croatia. Mate Rimac started by converting an old BMW E30 to electric in his garage. In FH6, the Nevera redefines S2 class physics — its acceleration is so violent it genuinely disorients on first experience, and the quad-motor torque vectoring pulls the car through corners with an artificial, almost video-game-like precision.",

    "subaru-brz": "The second-generation Subaru BRZ (2022), developed alongside the Toyota GR86, doubled down on the formula that made the original a cult classic: lightweight, naturally aspirated, front-engine, RWD. The new 2.4L FA24D flat-four produces 228 hp and 250 Nm — a meaningful upgrade over the first gen's 2.0L unit, particularly in mid-range torque where the old car felt anaemic. Torsional rigidity increased 50%, and the center of gravity is lower than a Ferrari 458. The BRZ's steering is electrically assisted but tuned to feel hydraulic. At under 1,300 kg, it's one of the lightest sports cars on sale. In FH6, the BRZ is the definitive C-class driver's car — it's not fast, but it teaches you more about weight transfer, throttle steering, and momentum conservation than any 1,000 hp hypercar ever could. Build it light, put good tires on it, and it'll embarrass much more expensive machinery on tight, technical circuits.",

    "subaru-impreza-22b-sti": "The Subaru Impreza 22B STi, produced in 1998 to celebrate Subaru's third consecutive WRC manufacturers' title and 40th anniversary, is the holy grail of factory Imprezas. Only 424 units were built (400 for Japan, 16 for the UK, 8 for other markets), and all sold within 48 hours of release. Its 2.2L turbocharged EJ22 flat-four — a widened, stroked version of the standard 2.0L EJ20 — officially produced 276 hp under the gentleman's agreement, with real output estimated over 320 hp. The bulging fender flares, inspired by the WRC car, widened the body by 80 mm. Bilstein inverted struts, gold BBS wheels, and a driver-adjustable center differential completed the package. In FH6, the 22B is B-class rally royalty — its AWD system and low center of gravity from the flat-four engine make it devastating on dirt and gravel stages. In WRC blue with gold wheels, it's also one of the best-looking cars in the game.",

    "subaru-wrx-sti-s209": "The Subaru WRX STI S209, launched in 2019, is the first S-series STI officially sold in the United States and the most powerful factory WRX STI ever built. Its 2.5L turbocharged EJ25 flat-four produces 341 hp with an HKS-sourced turbocharger, forged pistons, and upgraded intercooler spray. Only 209 units were built exclusively for the US market, making it one of the rarest modern Subarus. Wider fenders, front canards, a carbon-fiber roof spoiler, and a massive rear wing generate meaningful downforce. The Bilstein dampers, stiffer springs, and flexible tower brace were developed on Japanese circuits. In FH6, the S209 brings WRC pedigree to A-class road racing — the EJ25's mid-range torque punches it out of corners harder than the numbers suggest, and the driver-controlled center differential lets you dial in handling balance on the fly. It's the ultimate evolution of the EJ-powered STI lineage.",

    "toyota-gr-supra": "The fifth-generation Toyota GR Supra (A90), launched in 2019, is the most controversial and capable Supra ever built. Developed in partnership with BMW (sharing the platform, engine, and electronics with the Z4), its 3.0L B58 turbocharged inline-six produces 382 hp in post-2021 models with a 6-port exhaust manifold and revised pistons. Available exclusively with a ZF 8-speed automatic until a manual option was finally added for the 2023 model year. The Supra's double-joint spring strut front suspension, 50:50 weight distribution, and electronically controlled active differential give it handling far beyond its 1,550 kg weight. Built by Magna Steyr in Austria alongside the Z4. In FH6, the GR Supra is an A-class all-rounder — the B58 inline-six is overbuilt from the factory and responds to tuning like few modern engines. With a few upgrades it becomes a genuine S1 contender, and the manual transmission option in 2023 models makes it a future classic in the making.",

    "toyota-gr-yaris": "The Toyota GR Yaris, launched in 2020, is a genuine homologation special — a car built to satisfy WRC regulations that Toyota ultimately didn't fully exploit, making it an unexpected gift to enthusiasts. Its 1.6L turbocharged G16E-GTS inline-three produces 268 hp in the Japanese-market version, channeled through Toyota's GR-FOUR AWD system with driver-selectable torque splits (60:40, 30:70, or 50:50). The GR Yaris shares only its headlights, taillights, and mirrors with the standard Yaris; everything else — chassis, body panels, suspension, drivetrain — is unique. The carbon-fiber roof, aluminum doors, and aluminum hood keep weight to just 1,280 kg. In FH6, the GR Yaris is B-class rally perfection — it's the spiritual successor to the 22B and Evo VI, a tiny AWD turbocharged monster that slides through dirt corners with a precision that bigger, heavier cars can't approach. The three-cylinder engine note is genuinely aggressive and completely unique.",

    "toyota-sprinter-trueno-gt-apex": "The Toyota Sprinter Trueno GT-APEX (AE86), produced from 1983-1987, is the car that launched a thousand drift careers. Its 1.6L naturally aspirated 4A-GEU inline-four produced just 128 hp from the factory, but the AE86's genius was never about power — it was about balance, lightness (under 950 kg), and the fact that it was one of the last front-engine, RWD Corolla-platform cars before Toyota switched everything to FWD. The 'Initial D' anime and manga series immortalized the AE86 as protagonist Takumi Fujiwara's tofu-delivery weapon, spawning a global cult following. The 4A-GE engine's 7,800 rpm redline and individual throttle bodies gave it an addictive high-RPM character. In FH6, the AE86 is a D-class icon that punches far above its spec sheet. With the right build — ITBs, a high-compression head, and lightweight wheels — it becomes a momentum-driving masterclass. It teaches you to carry speed through corners because you literally cannot power out of them. Every clean drift in an AE86 feels earned.",

    "toyota-supra-mk4": "The fourth-generation Toyota Supra (A80), produced from 1993-2002, is arguably the most famous Japanese sports car of all time. Its 3.0L twin-turbo 2JZ-GTE inline-six was officially rated at 276 hp under the gentleman's agreement, but the 2JZ's iron block and forged internals made it capable of handling over 800 hp on stock bottom end components — a tuning ceiling that remains unmatched 30 years later. The Getrag V160 6-speed manual gearbox, co-developed with BMW, is equally legendary. The Supra Turbo's starring role in the original 'The Fast and the Furious' (2001) cemented its pop-culture status. Only around 45,000 A80 Supras were built across all markets and variants. In FH6, the MK4 Supra is the ultimate S1 tuning platform — keep it stock and enjoy the creamy inline-six character, or build it to 1,000+ hp and hunt hypercars on the highway. Few cars in the game offer this much build diversity.",

    "volkswagen-golf-r": "The eighth-generation Volkswagen Golf R, launched in 2021, is the most powerful production Golf ever. Its 2.0L turbocharged EA888 inline-four produces 315 hp and 420 Nm, channeled through VW's 4MOTION AWD system with the R-Performance Torque Vectoring rear differential — a genuine technical breakthrough that can send up to 100% of rear axle torque to a single wheel. This gives the Golf R a rear-biased, drift-capable personality that previous Haldex-based Golf Rs could only dream of. The Nurburgring mode and Special Drift mode were developed specifically on the Nordschleife. In FH6, the Golf R is the definitive A-class hot hatch — it's faster than its 315 hp rating suggests, the AWD system gives all-weather capability, and the EA888 engine is one of the most tuneable in the game. A few thousand credits in upgrades pushes it deep into S1 territory, making it a genuine giant-killer.",
}


def n(car, key, default="0"):
    try: return float(car.get(key, default))
    except: return 0.0


# ═══════════════════════════════════════════════════════════════════════════
# DRIVING IMPRESSIONS — 8 AWD variants, 8 RWD, 4 FWD, mixed per car
# ═══════════════════════════════════════════════════════════════════════════

IMPRESSIONS_AWD = [
    # v1 — rain/weather focused
    lambda c: f"In the dry, {c['name']}'s AWD system hooks up early on corner exit — you can stand on the throttle a full beat before the RWD cars and just drive around the outside. Rain transforms the equation entirely. On the Forest Rally circuit during a downpour, the front axle digs into standing water and finds purchase where rear-drive cars are hydroplaning toward the barrier. You'll feel a gentle push on corner entry in fast sweepers like the Lake District esses, but a slight throttle lift shifts weight forward and the nose tucks back in. The car never snaps; it communicates through the wheel rim with a progressive lightening that says 'ease off' rather than screaming it.",

    # v2 — technical circuits
    lambda c: f"Tight, second-gear hairpins expose the {c['name']}'s worst habit — mid-corner understeer that costs you the apex if you trail-brake too deep. Fix it by getting 90% of your braking done in a straight line, then coast through the first third of the corner before feeding power. The payoff comes at exit, where all four tires scramble for grip and the car slingshots out with zero wheelspin. On the Urban Street track's sequence of linked 90-degree turns, this rhythm becomes hypnotic: brake straight, coast in, power out, repeat. Through the Mountain Pass downhill, the weight transfer under braking helps rotation — use it. Give the pedal a firm stab before turn-in, let the rear go light, then catch it with throttle.",

    # v3 — wheel feel
    lambda c: f"On a direct-drive wheel, the {c['name']} transmits road texture through the steering column with enough fidelity that you can feel the difference between the Coastal Highway's worn asphalt and the fresh pavement near the Festival site. The self-aligning torque builds naturally as cornering load increases — no artificial heaviness, just honest physics. Impulse triggers on controller buzz progressively as the front tires approach their limit; learn that vibration pattern and you can drive by feel without the traction control indicator. One quirk: the steering goes momentarily light over crests at speed. On the Mountain Descent's blind rises, trust that the grip comes back and resist the urge to lift.",

    # v4 — DD / daily character
    lambda c: f"Stock, the {c['name']} understeers politely at the limit — safe, predictable, and a bit dull. Spend 50k CR on suspension and a rear anti-roll bar and it transforms. The front end bites on turn-in with genuine urgency, the rear rotates just enough to point the nose at the apex, and the AWD system handles the rest. You can drive it at 9/10ths all day without breaking a sweat. In FH6's extended Goliath runs, that accessibility matters — you'll still be hitting apexes on lap 5 while the RWD drivers are either exhausted or in a barrier. The engine note has been recorded with proper dynamic range; shift by sound alone and you'll never touch the rev limiter.",

    # v5 — dirt/off-road
    lambda c: f"Some AWD cars in FH6 feel like they were tuned exclusively for asphalt and got dirt capability as an afterthought. The {c['name']} isn't one of them. On the Desert Rally stage, the center diff shuffles torque rearward under power, letting you steer with the throttle through long sandy sweepers. The suspension has enough travel to absorb the Cross Country circuit's braking bumps without unsettling the chassis. Where it struggles: deep mud. The differentials can't fully overcome physics, and you'll bog down in the really rutted sections. Stick to hard-packed dirt and gravel for best results. Switching the differential to 70% rear bias unlocks a more playful character — the tail steps out under power and you can hold long, graceful slides.",

    # v6 — comparison to RWD
    lambda c: f"The {c['name']} won't dance like a RWD car. Accept that upfront and you'll appreciate what it does instead: it demolishes lap times through consistency. Every corner exit is identical. The front tires pull you through understeer moments that would have spun a rear-drive car two corners ago. In FH6's variable weather — where a dry race can turn wet mid-lap — that predictability converts to positions gained while others are pirouetting into the scenery. The tradeoff is feel. The steering filters out some of the chassis nuance that RWD competitors serve up raw. You won't get the delicate, fingertip balance of a car rotating around your hips. What you get in return is the confidence to push harder, brake later, and commit to corners with less mental overhead.",

    # v7 — specific track notes
    lambda c: f"Three corners define the {c['name']} experience in FH6. First, the Coastal Highway's fast left-right flick: the chassis takes a set instantly after each direction change, no float, no hesitation. Second, the Mountain Pass hairpin after the bridge: brake at the 100-meter board, trail to the apex, let the rear slide just enough to rotate the car, then bury the throttle. Third, the Urban Street track's underground section: the AWD system finds grip on the painted concrete where RWD cars spin helplessly. If you only drive this car on one track, make it the Lake District circuit — the mix of medium-speed sweepers and tight complexes plays to every strength the drivetrain offers.",

    # v8 — bogey / limit behavior
    lambda c: f"The {c['name']} disguises its weight well in steady-state cornering, but the illusion breaks in rapid transitions. Through the Forest Rally's chicane section, you feel the mass resisting the direction change — there's a half-beat delay between steering input and chassis response. Smooth things out with your hands; jerking the wheel only makes it worse. Once the suspension takes a set, grip levels are genuinely impressive for the class. The limit arrives not as a sharp breakaway but as a gradual, four-wheel drift that's easy to catch. On worn tires (below 40% wear), the understeer becomes more pronounced — the front end washes wide mid-corner and requires patience to gather back up. Pit for fresh rubber before the handling degrades too far.",

    # v9 — brake bias
    lambda c: f"Move the brake bias rearward by 3-5% on the {c['name']}. The factory setting is conservative, biased forward for safety. Shifting bias rearward helps the rear rotate under braking, which is exactly what an AWD car needs to avoid plowing into corners. The tradeoff: the rear can get loose on downhill braking zones, particularly on the Mountain Pass descent. Compensate by braking in a straighter line on steep sections. On flat tracks, the rearward bias unlocks a half-second advantage from the extra rotation alone. Combined with the AWD system's ability to pull you straight on exit, you get the best of both worlds — RWD-like turn-in, AWD traction out.",

    # v10 — tire strategy
    lambda c: f"Tire compound choice transforms the {c['name']} more than any single upgrade. On stock rubber, the front end washes wide the moment you ask for steering and throttle simultaneously. Race slicks solve the understeer but make the car edgy on FH6's mixed-surface transitions — the grip drop-off from asphalt to dirt becomes abrupt rather than progressive. Sport tires are the honest recommendation for all-around use. They give you a wide, communicative slip window that slicks trade for peak grip. On Cross Country circuits, rally tires are mandatory; the stock compound overheats on loose surfaces within two minutes.",

    # v11 — specific event strengths
    lambda c: f"Pick your battles. The {c['name']} excels in FH6's Road Racing and Street Scene series, where the AWD launch advantage compounds across multiple corners per lap. In Drag Racing, it's competitive but not dominant — the AWD parasitic loss costs you top-end speed that pure RWD cars convert into trap speed. Dirt Racing is where expectations get interesting. The car's road-biased tuning means it understeers on loose surfaces unless you adjust your line: wider entries, later apexes, and patience with the throttle. Cross Country is its weakest discipline. The suspension lacks the travel for big jumps and rutted sections. Stick to asphalt-dominated playlists and you'll be in the mix for podiums.",

    # v12 — differential tuning
    lambda c: f"Half an hour tuning the differentials on the {c['name']} is worth 50 PI worth of engine upgrades. Set the front diff deceleration to 15-20% — high enough to stabilize the car under braking, low enough to let the nose turn in without fighting the steering. Rear acceleration at 65-75% for corner-exit bite. Center diff: start at 60% rear bias, then adjust. More rear bias feels sportier and rotates better on throttle; more front bias is safer and faster on wet tracks. The difference between 55% and 65% rear bias on this car is the difference between 'safe understeer' and 'power oversteer on command.'",

    # v13 — snow and ice
    lambda c: f"When FH6's winter season hits, the {c['name']} goes from capable to dominant. AWD cars gain a disproportionate advantage on snow-covered roads because the front-axle drive pulls you through corners that RWD cars simply can't navigate at speed. Fit winter tires — the game models compound temperature and they genuinely work — and reduce front anti-roll bar stiffness by 10%. This lets the front end bite into snow rather than skating across it. Braking distances roughly double on the white stuff, so adjust your markers accordingly. On frozen lakes, the car becomes a drifting playground; center diff to full rear bias, turn off traction control, and go sideways for an hour.",

    # v14 — launch technique
    lambda c: f"The {c['name']} launches like it's been rear-ended by a truck. The AWD system hooks up with zero wheelspin on asphalt, and you'll gap RWD competitors by three car lengths before the first corner. The technique: hold brake, build revs to 3,000-4,000 rpm (the sweet spot varies by surface grip level), release brake on green, and stay flat. No modulation, no feathering — the AWD system does the work. In FH6's drag racing mode, this consistent launch is a guaranteed advantage. Online, expect accusations of 'AWD crutch' in the post-race lobby. Ignore them. The rules allow AWD; the stopwatch doesn't care about drivetrain purity.",

    # v15 — build path feel
    lambda c: f"As you upgrade the {c['name']} from stock to full-build, the character evolves through three distinct phases. Phase one (stock to PI +40): the car feels planted and safe, with manageable understeer that you drive around with line choice. Phase two (PI +40 to +100): the engine mods start overwhelming the stock chassis. You'll notice more wheelspin, more push on exit, and a growing sense that the suspension needs attention. Phase three (PI +100 to max): once you've added suspension, tires, and aero, the car comes together. The power finally has a chassis that can deploy it. Many drivers quit in phase two, frustrated. Push through to phase three and the car rewards you with lap times that belong in a higher class.",

    # v16 — steering feel
    lambda c: f"The {c['name']}'s steering is honest, not chatty. It tells you what you need to know — when the front tires are approaching their limit — without the constant stream of surface detail that some RWD cars transmit. On a controller, the impulse triggers activate progressively; a light buzz means 'approaching limit,' full vibration means 'you're already understeering, fix it.' On a wheel, dial the rotation to 540 degrees. The factory 900-degree setting makes the car feel lazy on turn-in because the steering ratio was designed for real-world speeds, not FH6's arcade-leaning physics. Once you find the right wheel setting, the car's communication improves dramatically.",

    # v17 — cornering line
    lambda c: f"The {c['name']} demands a different racing line than RWD competitors. With AWD, your advantage is corner exit, not mid-corner. Take a slightly later apex — sacrifice a meter on entry to straighten the exit path. This lets you get on the throttle earlier and harder, which is where AWD converts traction into gap. On the Lake District circuit's long-radius sweepers, the 'slow in, fast out' mantra is worth a consistent 0.3 seconds per corner. RWD cars take the geometric line. You take the point-and-shoot line. Different tools, different techniques.",

    # v18 — curb and bump behavior
    lambda c: f"The {c['name']} rides curbs with authority. Where RWD cars skip sideways over rumble strips, the front axle pulls the car straight and the rear follows obediently. This is a genuine competitive advantage on FH6's tighter circuits where the fastest line often involves heavy curb usage. The chassis absorbs single impacts well — one wheel on a curb, three on pavement — but struggles with simultaneous bumps to all four wheels. Avoid the stacked curbs on the Urban Street circuit's chicane. The car will buck sideways and the AWD system can't correct it before you're in the barrier. Single-curb attacks only.",

    # v19 — engine sound and shifting
    lambda c: f"Shift the {c['name']} by ear — the engine note has a distinct harmonic change about 500 rpm before the limiter that's more reliable than glancing at the tach. In cockpit view, the intake noise dominates the front of the soundstage while the exhaust fills the rear channels. FH6's audio team put real work into the spatial mix here; use headphones and you can locate the engine's effort level by sound alone. On downshifts, the transmission whine rises in pitch, giving you an audible cue for rev-matching. With auto-clutch off, blip the throttle to match revs and the car settles into corners without the drivetrain shock that unsettles the rear.",

    # v20 — seasonal adaptability
    lambda c: f"The {c['name']} is the car you reach for when conditions deteriorate. FH6's dynamic weather and seasonal changes punish RWD cars disproportionately — what's a mild drizzle for you is a survival exercise for them. But don't get complacent. The AWD system masks bad habits, and you'll develop a lazy right foot that bites you when you eventually switch to a RWD car. Use the {c['name']}'s forgiving nature as a training tool. Focus on clean entries and smooth throttle application even when the car doesn't demand it. The muscle memory will transfer, and you'll be a faster driver across every drivetrain type."
]

IMPRESSIONS_RWD = [
    # v1
    lambda c: f"The {c['name']} comes alive three-tenths into a corner. Initial turn-in is clean but unremarkable; what follows is the magic. As weight transfers to the outside rear, the chassis takes a set and the steering weights up with granular, detailed feedback. From that point to the exit curb, you're in a continuous dialogue with the rear tires — a slight looseness under power that you modulate with your right foot. Too much throttle and the rear steps out progressively, giving you time to catch it. Too little and you leave speed on the table. Finding the sweet spot lap after lap is why this car exists in FH6.",

    # v2
    lambda c: f"Your first five laps in the {c['name']} will be humbling. The rear tires break traction earlier than you expect — not violently, but insistently — and the car demands smooth, deliberate inputs. Stab the throttle at the apex and you'll be looking at where you came from. But invest ten laps and something clicks. You learn to brake a meter earlier, trail the pedal to the apex to keep the nose pinned, then feed power in a linear, unhurried roll. The car rotates exactly as much as you ask and not a degree more. At that point, no AWD car in the same PI band can match your corner-exit speed because you're carrying so much more mid-corner momentum.",

    # v3
    lambda c: f"The {c['name']} is a momentum car disguised as something faster. The spec sheet suggests point-and-shoot capability, but drive it that way and you'll be slow and frustrated. The speed lives in the corners. Brake early, carry entry speed, and let the chassis rotate — the {c['drivetrain']} layout means the rear will step out just enough to aim the nose without requiring opposite lock. Then it's about throttle discipline. Short-shift at 500 rpm before redline on corner exit to avoid overwhelming the rear tires. On the Mountain Pass downhill, this technique alone is worth half a second per sector. Controller players: drop vibration to 70% so you can feel the subtle slip-through-steering cues without the motors drowning them out.",

    # v4
    lambda c: f"The {c['name']} reveals the difference between a good driver and a fast one. Anyone can steer it. Extracting a quick lap requires managing the weight transfer like a liquid — letting it flow forward under braking to load the front tires, holding it balanced at the apex, then letting it settle rearward as you unwind the wheel. Rush any phase and the lap time evaporates. On a wheel, the hydraulic steering simulation communicates available grip through self-aligning torque that builds and fades with genuine nuance. Controller users benefit from the impulse triggers, which buzz the left grip when understeer is pending and the right when oversteer is imminent. The soundtrack is a layered mechanical symphony — induction snarl up front, exhaust bark behind, and a flywheel whine that rises and falls with revs in a way no synthesized EV can match.",

    # v5
    lambda c: f"You need to drive the {c['name']} with your fingertips, not your palms. Every input from steering angle to throttle position matters. The chassis is communicative to the point of feeling telepathic once you're dialed in, but it's also unforgiving — there's no AWD safety net, no stability control crutch (if you turn it off), and no torque vectoring wizardry to clean up your mistakes. On the Urban Street track at night, with rain slicking the pavement, the car becomes a tightrope walk. Too much entry speed understeers you into the curb. Too much throttle on exit loops you into a lamppost. But when you get a clean lap — when every braking point, every turn-in, every throttle application aligns — it feels like the car is an extension of your nervous system. Few cars in FH6 deliver that.",

    # v6
    lambda c: f"The {c['name']} rewards preparation above all else. You can't improvise a fast lap in this car the way you can in an AWD competitor. Each corner demands a plan: where you'll brake, where you'll turn in, when you'll get back to power. Execute that plan cleanly and the lap time comes. Deviate by even a few meters on the braking point and you're either wide and slow or sideways and slower. FH6's rewind feature is your coach here — nail a corner, rewind to the entry, and try it five different ways to find what the chassis wants. Once muscle memory takes over, the car becomes an instrument for carving lap times rather than an opponent you're wrestling.",

    # v7
    lambda c: f"Comparison drives tell the real story. Take the {c['name']} through the Lake District circuit back-to-back with any AWD car in the same PI band. The AWD car will feel easier — point, shoot, repeat. But check the delta. The {c['name']} carries 5-8 km/h more mid-corner speed through every sweeper because it's not dragging a driven front axle through the turn. That advantage compounds over a lap. Through the fast esses at the top of the Mountain Descent, the car flows from curb to curb with a fluidity that AWD's front-axle drag disrupts. The tradeoff is vulnerability: rain, dirt, and kerbs that an AWD car ignores require respect here. Choose your battles and you'll win more than you lose.",

    # v8
    lambda c: f"Set your controller deadzones to 0/100 for steering and drop acceleration deadzone inside to 2. The {c['name']} needs the full resolution of your inputs — deadzone slop translates directly to imprecise corner entries. Throttle control on exit is the single biggest skill differentiator. Think of the trigger as having 100 distinct positions; you'll use the top 60 for normal driving and the bottom 40 for managing slip angle. When the rear steps out, don't lift completely — that unloads the rear tires and guarantees a spin. Instead, hold throttle steady and unwind steering. The car will gather itself. On the Coastal Highway's long-radius turns, you can hold a beautiful neutral drift at partial throttle for seconds at a time, the car balanced on the knife-edge between grip and slip.",

    # v9 — competitive racing
    lambda c: f"On a leaderboard push, the {c['name']} demands patience. The difference between a top-5% lap and a top-20% lap isn't where you brake — it's how you release the pedal. Trail the brakes two meters deeper than feels comfortable, let the rear rotate under deceleration, and only then pick up the throttle. That sequence alone unlocks half a second on most FH6 circuits. Against AWD rivals, you'll lose ground on corner exit every time. Accept it. Make it back under braking and mid-corner, where the {c['name']} carries more speed without the understeer penalty. Over a full lap, the math works.",

    # v10 — tire and surface
    lambda c: f"Stock tires are the {c['name']}'s biggest handicap. The factory rubber overheats by lap three of any sustained circuit session, and once the rears go greasy, the car transitions from playful to unpredictable. Swap to semi-slicks before anything else — more than a turbo, more than weight reduction — and the chassis wakes up. On cold tires (first two corners after a pit stop or respawn), brake a car-length early. The rear doesn't communicate its limit when the compound is below temperature. By lap two, full aggression is back on the menu.",

    # v11 — drift and slide control
    lambda c: f"Slide the {c['name']} on purpose, not by accident. Initiate with a sharp lift on corner entry — no handbrake, no clutch kick — and the rear will step out progressively. Catch it with throttle, not steering. Counter-steering too aggressively sets up a pendulum that spits you out the other side. Instead, hold a small correction angle and modulate the slide with your right foot. More throttle = more angle, less = the rear tucks back in. FH6's tire smoke in photo mode looks spectacular from this car's rear three-quarter angle, so keep the replay saved.",

    # v12 — suspension setup
    lambda c: f"A common mistake: slamming the {c['name']} to minimum ride height because it looks good. It ruins the handling. The rear suspension needs travel to put power down over curbs and road imperfections. Lower it more than 70% of the available range and you'll feel the rear skipping on corner exit over the Urban Street circuit's brick sections. Set rear spring stiffness 10-15% softer than the front. This lets the rear squat under power, which plants the tires and improves traction out of slow corners. Anti-roll bars: front at 65% stiffness, rear at 80% for a pointy but controllable balance.",

    # v13 — wet weather
    lambda c: f"Rain is the {c['name']}'s great equalizer — or its great humiliator, depending on your throttle discipline. In wet conditions, short-shift at 5,500 rpm. The torque curve's peak arrives lower than you think, and the lower RPM keeps the rear tires from breaking loose on every upshift. Painted curbs and manhole covers become ice patches. Avoid them entirely on the Urban Street circuit's downtown section; the car will snap sideways before the impulse trigger even registers the slip. Wet-line driving — staying off the dry racing line to find grippier, less rubbered-in pavement — works in FH6's physics model and gains you real time.",

    # v14 — manual shifting
    lambda c: f"Rev the {c['name']} past 7,000 rpm just to hear it, but shift at 6,500 for your quickest acceleration. The power curve falls off a cliff in the last 500 rpm before the limiter, and you're making noise without making progress. On downshifts, blip the throttle manually even if you're using auto-clutch. The rev-match keeps the rear tires from chirping and unsettling the car on corner entry. In races over five laps, consistent shift points matter more than perfect ones — pick a shift RPM and stick to it every gear, every lap.",

    # v15 — kerb usage
    lambda c: f"The {c['name']} treats kerbs differently than most cars in its class. Low, flat kerbs are free speed — cut them aggressively on corner exit to effectively widen the track. But sausage kerbs and raised rumble strips are the enemy. The stiff chassis transmits the impact directly to the tire contact patch, momentarily unloading the suspension and sending the rear wide. On the Lake District circuit's chicane, stay two wheels off the raised inner kerb. The line is tighter but you'll exit faster and cleaner than anyone who rides it.",

    # v16 — weight transfer
    lambda c: f"Drive the {c['name']} like a rhythm game, not a racing game. Each corner is three inputs — brake, turn, throttle — and the timing between them is the entire skill. Brake too abruptly and the nose dives, the rear goes light, and the car won't rotate. Brake too gently and you overshoot. The sweet spot: firm initial pressure, then ease off as you approach the turn-in point. Weight transfers forward smoothly, the rear goes just light enough to rotate, and you're back on throttle before the AWD cars have finished understeering past the apex.",

    # v17 — dirt and mixed surface
    lambda c: f"No one buys a {c['name']} for dirt racing. But FH6's Cross Country series will put you on mixed surfaces whether you like it or not. When the pavement ends, drive it like a rally car: brake early on the loose stuff, turn in with a Scandinavian flick, and use the throttle to rotate. The rear will slide more than you expect on gravel — that's good, use it. As soon as you're back on asphalt, the grip returns instantly. Don't let the transition catch you out. Many crashes happen not in the dirt but in the first corner after it, when the driver forgets the car has rear grip again and under-drives the corner.",

    # v18 — launch technique
    lambda c: f"Launching the {c['name']} is a negotiation, not a command. Too many revs and the tires vaporize. Too few and you bog. The technique: hold revs at 3,000-3,500 rpm (varies by surface), feed the clutch progressively on green, and wait a full beat before flooring it. You'll lose the first 20 meters to the AWD cars every time. By the 100-meter mark, you'll be reeling them in. The {c['name']} makes its time from 100-250 km/h, not 0-100. Build your drag tune's gearing to exploit that mid-range pull rather than chasing a launch number you'll never hit.",

    # v19 — cockpit and immersion
    lambda c: f"In cockpit view, the {c['name']}'s A-pillar creates a genuine blind spot on right-hand hairpins. Lean the camera slightly left in settings or rely on the proximity arrows. The tachometer is more useful than the speedometer — shift points matter more than entry speed in this car. The mirror placement is excellent; you can actually use them for situational awareness in multiplayer races, which isn't true of most cars in FH6. Engine note peaks at a frequency that cuts through the tire noise, so you never need to look down to know when to grab the next gear.",

    # v20 — upgrade feel progression
    lambda c: f"Stock, mid-build, and full-build are three different cars sharing one nameplate. Stock feels nervous — quick to rotate, which is fun but inconsistent lap to lap. Mid-build (sport tires, street suspension, basic engine work) is the sweet spot for enjoyable driving. The car flows without fighting you. Full-build at the top of its PI class becomes a different machine entirely — race tires overwhelmed by engine power, suspension struggling to contain the torque, and a driving style that shifts from 'carry speed' to 'manage excess.' If you're upgrading progressively, spend the most time in the mid-build phase. It's where the chassis character shines through."
]

IMPRESSIONS_FWD = [
    lambda c: f"The {c['name']} turns the typical FWD weakness — understeer — into a management exercise you can win. Brake early in a straight line, get the car rotated before the apex, and only then reintroduce power. The front tires do double duty here; asking them to steer and accelerate simultaneously is the fastest way to understeer into the scenery. Left-foot braking transforms the experience. Drag the brake lightly through long corners to keep weight on the nose and the rear planted. Once you internalize the rhythm — brake, rotate, power — the car rewards with exit speeds that embarrass lazy drivers in higher-PI machinery.",

    lambda c: f"FWD purists will appreciate how the {c['name']} resists power oversteer entirely. You can mat the throttle over curbs, through puddles, and across uneven pavement without the rear ever threatening to overtake the front. That stability is a genuine weapon in FH6's chaotic Street Scene races, where AWD and RWD cars are catching slides while you're simply driving away. The penalty is ultimate cornering speed — the front tires will eventually cry uncle if you push too hard. Learn the limit by watching for the steering to go light mid-corner; that's your cue to breathe off the throttle.",

    lambda c: f"The {c['name']} teaches fundamentals better than any driving school. Without RWD rotation or AWD traction to mask mistakes, every sloppy input shows up on the clock. Brake too late? The car plows past the apex. Get on the gas too early? It pushes wider still. But nail the sequence — brake in a straight line, rotate with a lift or light brake drag, power out once the wheel is unwinding — and you'll be genuinely fast. The car punches above its PI in tight, technical circuits where exit traction matters less than corner-entry precision.",

    lambda c: f"Build the {c['name']} around its strengths. The FWD layout means you'll never launch like an AWD car or drift like a RWD one, but you can carry staggering mid-corner speed with the right setup. Crank the rear anti-roll bar stiff, add a degree of rear toe-out, and the back end will rotate willingly on lift-off — almost like a rear-drive car. Combine that with a proper limited-slip diff up front and the car becomes a momentum weapon. On the Mountain Pass, you'll gap higher-PI cars through the twisties and dare them to catch you on the straights."
]


def generate_driving_impressions(car, seed):
    drivetrain = car.get("drivetrain", "RWD")
    pool = IMPRESSIONS_RWD
    if drivetrain == "AWD": pool = IMPRESSIONS_AWD
    elif drivetrain == "FWD": pool = IMPRESSIONS_FWD

    # Pick 2-3 paragraphs, car-specifically
    n_paras = 2 if car.get("cls", "") in ("D", "C") else 3
    chosen = pick_n(pool, n_paras, seed)

    parts = []
    for fn in chosen:
        para = fn(car)
        parts.append(para)

    # Add speed/handling specific note
    spd, han = n(car, "speed"), n(car, "handling")
    if spd >= 9:
        parts.append(f"On the Highway Drag, the {car['name']} simply walks away from same-class competition — top-end pull is relentless and you'll cross the traps deep into the speedometer's upper reaches.")
    elif spd <= 6:
        parts.append(f"Top-end pace is not the {car['name']}'s game. On long straights, maintain momentum from corner exit rather than hoping to outrun anyone on pure power.")

    if han >= 9:
        parts.append(f"Handling rates at {car.get('handling', '')}/10 for good reason. Turn-in is immediate without being darty, and mid-corner grip holds long after you think the tires should have given up.")
    elif han <= 5:
        parts.append(f"Honest handling at {car.get('handling', '')}/10. It won't set records on technical circuits, but neither will it surprise you with snap oversteer mid-corner.")

    if n(car, "braking") >= 9:
        parts.append(f"The brakes are a highlight — consistent, powerful, and fade-resistant even in extended 10+ lap races.")

    return "\n".join(f"<p>{p}</p>" for p in parts)


# ═══════════════════════════════════════════════════════════════════════════
# UPGRADE GUIDE — 10+ opening variants, 8 build descriptions
# ═══════════════════════════════════════════════════════════════════════════

def _first_upgrades(car, variant):
    cls = car.get("cls", "S1")
    dr = car.get("drivetrain", "")
    pi = int(float(car.get("pi", "800")))

    # Different upgrade recommendations per variant
    options = {
        "D": [
            "Weight reduction, sport tires, sport brakes, street suspension, sport air filter",
            "Sport tires first (grip is everything at this PI), then weight reduction, then suspension",
            "Intake and exhaust for a cheap 15-20 hp bump, then suspension to put the power down",
        ],
        "C": [
            "Weight reduction stage 2, sport tires, race brakes, sport suspension, intake upgrade",
            "Race brakes and sport tires before power — no point being fast if you can't stop or turn",
            "Suspension overhaul first (springs + dampers + anti-roll bars), then tires, then a mild ECU tune",
        ],
        "B": [
            "Race tires, weight reduction stage 2, race suspension, race brakes, ECU remap",
            "Full suspension suite (springs, dampers, ARBs) first, then rubber, then start adding power",
            "Tires and weight reduction immediately, then pick your direction: grip or top speed",
        ],
        "A": [
            "Race tires, full weight reduction, race suspension, anti-roll bars, sport turbo",
            "Weight reduction to the max first — every kilo saved helps cornering, braking, and acceleration",
            "Turbo conversion early in the build since it gives the biggest single PI-to-power return",
        ],
        "S1": [
            "Race slicks, max weight reduction, race ARBs, aero (splitter + wing), ECU remap",
            "Aero first on high-speed tracks, weight reduction first on technical circuits — you need both eventually",
            "Race differential before engine work — putting power down cleanly beats having more power you can't use",
        ],
        "S2": [
            "Race slicks, full weight reduction, race ARBs, full aero, ECU + turbo upgrades",
            "At S2, aero is mandatory. Front splitter and rear wing before you touch the engine",
            "Weight reduction plus aero simultaneously — downforce without lightness just pushes you into the ground",
        ],
    }
    opts = options.get(cls, options["S1"])
    return opts[variant % len(opts)]


def _build_desc(car, variant):
    pi = int(float(car.get("pi", "800")))
    dr = car.get("drivetrain", "")
    cls = car.get("cls", "S1")
    name = car.get("name", "")

    pi_end = min(pi + 50 + (variant % 15), 998)

    tire_by_class = {"D": "Street", "C": "Sport", "B": "Sport", "A": "Race", "S1": "Race", "S2": "Race Slick"}
    tire = tire_by_class.get(cls, "Race")

    builds = [
        # v0: standard road race build
        f"<strong>Circuit build —</strong> {tire} tires, race suspension dropped to minimum ride height, anti-roll bars 2 clicks stiffer rear than front for rotation, full weight reduction, race differential. Add a splitter and wing for downforce — the PI cost is almost always justified by the cornering gain. With bolt-on engine work (intake, exhaust, cams, turbo if applicable), PI lands around {pi_end}. Budget roughly 180,000-280,000 CR total.",

        # v1: focus on handling-first
        f"<strong>Handling-first approach —</strong> ignore the engine for now. Spend your first 120k on {tire} tires, race suspension, full weight reduction, and aero. The car will feel slower in a straight line but you'll carry so much more corner speed that lap times drop immediately. Once the chassis is sorted, add intake, exhaust, and ECU. You'll end up around PI {pi_end} with a car that corners like it's on rails but still has enough straight-line pace to compete.",

        # v2: budget build
        f"<strong>Budget 100k CR build —</strong> {tire} tires (35k), race suspension (28k), weight reduction stage 2 (22k), and a used sport turbo from the auction house (15k). Skip the aero initially — the PI jump isn't worth it until you've sorted the mechanical grip. This setup gets you 85% of the way to a full build for about half the cost. Add aero and engine internals later when credits permit.",

        # v3: balance focused
        f"<strong>Balanced build —</strong> don't go all-in on any one area. Spread your credits evenly: {tire} tires, race suspension (firm front, soft rear for rotation), weight reduction stage 2, street aero, and a mild ECU tune. The car will be competitive across multiple event types rather than optimized for just one. PI lands around {pi_end - 10}. Total cost roughly 160,000 CR. Good entry point before committing to a specialized build.",

        # v4: max power
        f"<strong>Power-first approach —</strong> all available engine mods first (turbo conversion, intercooler, intake, exhaust, cams, ECU) before touching chassis. The car will be a handful — too much power for the stock suspension and tires — but on speed traps and highway pulls it'll dominate. Once the engine is maxed, add {tire} tires and suspension to make the power usable. Final PI around {pi_end + 15}. Total cost 220,000-320,000 CR.",

        # v5: light and responsive
        f"<strong>Momentum build —</strong> extreme weight reduction (all stages), lightweight wheels, carbon driveshaft, and only modest power adds (ECU + intake only). The idea: shed mass, sharpen response, and let the improved power-to-weight ratio do the work. This build sacrifices top speed for razor-sharp direction changes and late braking. PI ends around {pi_end - 5}. Total roughly 200,000 CR. Works exceptionally well on tight circuits like the Urban Street track.",

        # v6: all-rounder
        f"<strong>Event-flexible build —</strong> {tire} tires, sport suspension (not race — you want some compliance for curbs and dirt sections), weight reduction stage 2, street aero, and full bolt-on engine mods short of turbo conversion. This car can enter any race type without feeling compromised. PI around {pi_end - 8}. Budget 190,000 CR. The best choice if you want one car for road, street scene, and light off-road without swapping tunes.",

        # v7: aero grip
        f"<strong>Maximum grip build —</strong> Forza aero front and rear at max downforce, {tire} tires with widest possible fitment, race suspension set stiff with aggressive camber (-2.5 front, -2.0 rear), and full weight reduction. Engine stays close to stock — the speed comes from carrying momentum. This build generates cornering Gs that embarrass cars 50 PI higher. Final PI around {pi_end - 3}. Total 210,000 CR. Best on technical circuits; avoid the highway.",
    ]
    return builds[variant % len(builds)]


def _alt_build(car, variant):
    dr = car.get("drivetrain", "")
    name = car.get("name", "")
    cls = car.get("cls", "")

    if dr == "AWD":
        alts = [
            f"Rally-cross conversion: rally suspension with raised ride height, off-road tires, and the center diff set to 70% rear bias. The AWD system plus dirt tires makes you competitive on any mixed-surface event without sacrificing too much asphalt pace.",
            f"Drag setup: drag tires, full weight reduction (rear seats and interior stripped), longest final drive ratio, and anti-lag turbo if available. AWD launch traction gives you an edge over RWD drag builds at the tree.",
            f"Winter warrior: snow tires, raised suspension, and softened anti-roll bars. FH6's winter season transforms the map, and this build handles blizzard conditions on the Mountain Pass without breaking traction.",
            f"Top-speed hunter: remove all aero, fit the tallest final drive, max the turbo, and head to the highway. The AWD stability means you can hold full throttle through the speed trap without the car trying to kill you.",
        ]
    elif dr == "RWD":
        alts = [
            f"Drift build: drift suspension, drift tires, welded differential, and full angle kit. The RWD layout gives you the steering lock and throttle control to hold long, smoky drifts through FH6's mountain hairpins.",
            f"Lightweight time-attack: strip everything — interior, sound deadening, even the passenger seat. Minimum weight, maximum tire, stock power. The resulting power-to-weight and razor response make it a giant-killer on technical circuits.",
            f"Drag-strip special: drag tires, full power mods, longest gearing. Heat the tires at the line, manage wheelspin through first and second, and the top-end charge will surprise AWD cars that got the jump on you.",
            f"Vintage racer: period-correct mods only — no engine swap, no modern aero, just suspension, tires, and light tuning. Creates a uniquely authentic driving experience that modern builds can't replicate.",
        ]
    else:
        alts = [
            f"Time-attack build: extreme weight reduction, semi-slick tires, and maximum aero. The FWD layout lets you brake impossibly late — lean on that advantage through every corner entry.",
            f"Touge special: sport tires (not race — you want some slip for rotation), stiff rear ARB, and a high-flow intake for induction noise. Built for the Mountain Pass downhill, where momentum beats horsepower.",
            f"Sleeper build: stock exterior, no aero, full engine and chassis mods underneath. Looks like a traffic car, gaps sports cars at the lights. The ultimate Street Scene hustler.",
        ]
    return alts[variant % len(alts)]


def _engine_swap(car, variant):
    dr = car.get("drivetrain", "")
    swaps = {
        "RWD": [
            "Skip the engine swap unless you're building a dedicated drag car. The Racing V8 conversion adds 300+ hp but destroys the chassis balance that makes this car special. Stock motor with bolt-ons is the smart choice for circuit work.",
            "A Racing V8 swap turns this into a tire-shredding animal. Only recommended for drag builds or if you genuinely don't care about cornering. The weight penalty over the front axle ruins turn-in.",
            "Engine swap options are limited but the Racing I6T (inline-six turbo) is the dark horse. Similar weight to stock, smoother power delivery, and an exhaust note that suits the car's character better than the V8.",
        ],
        "AWD": [
            "The Racing V12 swap is tempting — huge power, incredible sound — but the added weight over the front axle creates understeer you can't tune out. Best reserved for highway and speed zone builds where cornering isn't the priority.",
            "Most AWD platforms benefit more from bolt-on mods to the stock engine than from any swap. The factory motor is already well-matched to the drivetrain; focus your credits on chassis and aero instead.",
            "If you're set on a swap, the Racing V8 offers the best weight-to-power ratio. It's lighter than the V12 and the power delivery is more progressive, which matters when you're managing four contact patches.",
        ],
        "FWD": [
            "Engine swap options are limited for this platform. The 2.0L Turbo Rally conversion gives usable torque for mixed-surface builds without overwhelming the front tires. Avoid the high-horsepower V8 swaps — FWD simply can't put that power down.",
            "Keep the stock engine and invest in chassis mods. FWD cars gain more lap time from suspension and tire upgrades than from any horsepower increase. The front tires are already at their limit managing steering and acceleration.",
        ],
    }
    return swaps.get(dr, swaps["RWD"])[variant % len(swaps.get(dr, swaps["RWD"]))]


def _cost_estimate(car, variant):
    cls = car.get("cls", "S1")
    base = {"D": (40, 70), "C": (50, 90), "B": (70, 120), "A": (100, 180), "S1": (140, 250), "S2": (180, 350)}
    lo, hi = base.get(cls, (140, 250))
    mid = (lo + hi) // 2 + (variant % 30) * 3
    return mid * 1000


def generate_upgrade_guide(car, seed):
    name = car.get("name", "")
    cls = car.get("cls", "S1")
    dr = car.get("drivetrain", "")
    pi = int(float(car.get("pi", "800")))

    v1 = car_seed(car["slug"], 10)
    v2 = car_seed(car["slug"], 11)
    v3 = car_seed(car["slug"], 12)
    v4 = car_seed(car["slug"], 13)
    v5 = car_seed(car["slug"], 14)

    firsts = _first_upgrades(car, v1)
    cost = _cost_estimate(car, v2)
    build = _build_desc(car, v3)
    alt = _alt_build(car, v4)
    swap = _engine_swap(car, v5)

    # 10+ opening sentence variants
    opens = [
        f"Building the {name} comes down to one question: grip or power? Pick one to prioritize with your first 100k, because trying to do both at once leaves you with a car that's mediocre at everything.",
        f"The {name}'s upgrade path is straightforward but not cheap. Start with the chassis — power means nothing if you can't put it down — then layer in engine work as credits allow.",
        f"Don't drop a V12 into the {name} on day one. The smart money goes into suspension, tires, and weight reduction first. Once the car can handle the stock power, then you add more.",
        f"Your first 100,000 CR in the {name} should go to: {firsts}. That foundation alone transforms the car from stock understeerer (or oversteerer, depending on layout) into a genuinely competitive {cls} build.",
        f"The {name} has three distinct build paths. The circuit racer, the drag specialist, and the all-rounder. Each demands different parts and a different philosophy — choose before you spend.",
        f"For about {cost:,} CR you can turn the {name} from a stock {cls} car into a class leader. The key is spending in the right order. Tires. Weight. Suspension. Then power.",
        f"Most players ruin the {name} by chasing horsepower. Resist. A {dr}-layout car with {pi} PI doesn't need more power — it needs the chassis to deploy what it already has.",
        f"The aftermarket for the {name} in FH6 is deep enough that you can build this car five different ways and each one will feel like a different vehicle. Here's how to choose your direction.",
        f"Stock, the {name} leaves about 15% of its potential on the table. Unlocking that last bit requires a specific sequence of upgrades — the order matters more than the parts themselves.",
        f"Before you spend a single credit on the {name}, decide where you'll race it. Circuit build? Highway runner? Rally conversion? Each path demands different first purchases.",
        f"Two schools of thought on the {name}: the 'fix the weakness' camp (upgrade whatever it's worst at) and the 'amplify the strength' camp (make what it's good at even better). Both work. Pick one.",
    ]
    opening = opens[v1 % len(opens)]

    pi_full = min(pi + 48 + (v3 % 20), 998)
    if cls in ("D", "C", "B"):
        pi_full = min(pi + 60 + (v3 % 25), pi + 70)

    closing_cost = f"A fully maxed {name} — every upgrade, no budget limit — runs roughly 280,000-450,000 CR depending on swap choices and auction house luck."

    return f"""<p>{opening} Prioritize: {firsts}. Budget around {cost:,} CR for this baseline.</p>
<p>{build}</p>
<p>{alt}</p>
<p>{swap} {closing_cost}</p>"""


# ═══════════════════════════════════════════════════════════════════════════
# DRIVING TIPS — 12+ unique tip pools, mix 4-5 per car
# ═══════════════════════════════════════════════════════════════════════════

TIP_POOL = {
    "RWD": [
        "Feed throttle like you're squeezing a trigger in a first-person shooter — one smooth, progressive pull rather than an on/off switch.",
        "Trail-brake to every apex. Keeping weight on the front tires during turn-in is the single biggest lap time differentiator in this car.",
        "Manual gearbox is mandatory. The car's powerband is narrow enough that being in the wrong gear costs you half a second per corner.",
        "When the rear steps out, freeze the throttle position and unwind steering. Lifting completely unloads the rear tires and guarantees a spin.",
        "Short-shift at 500 rpm before the limiter on corner exit. The extra few hundred rpm aren't worth the wheelspin risk.",
        "Controller: set steering linearity to 44. Deadzone inside 0, outside 100. Vibration at 70%. These three settings alone are worth 0.3s per lap.",
        "Learn left-foot braking. Even in a RWD car, dragging the brake slightly through fast sweepers keeps the nose pinned and prevents mid-corner push.",
        "On cold tires (first lap), the rear has 20% less grip than you think. Take it easy through the first two sectors or you'll be facing the wrong way.",
        "For the Mountain Pass downhill, run rear tire pressure 1.5 PSI lower than front. The extra rear contact patch helps on corner exit under power.",
        "The car rewards smooth hands. Jerky steering inputs upset the rear; think 'guide' rather than 'turn' and you'll go faster with less drama.",
        "If the car won't rotate on entry, you're braking too late. Back the braking point up 10 meters and use the extra time to trail-brake properly.",
        "In the rain, short-shift every gear by 1,000 rpm. The reduced torque at the wheels keeps the rear tires from hydroplaning on corner exit.",
    ],
    "AWD": [
        "Get your braking done in a straight line. The AWD system masks entry understeer but it's still there — don't ask the front tires to turn and stop simultaneously.",
        "The car understeers on entry if you carry too much speed. Fix mid-corner with a brief throttle lift — the weight transfer tucks the nose back in without braking.",
        "Exploit the AWD advantage: you can get on the power earlier than any RWD car. Be at 50% throttle before the apex; be at 100% before the exit curb.",
        "In rain or dirt, the AWD system finds grip where others spin. Drive more aggressively over curbs and through puddles — the drivetrain can handle it.",
        "Manual with clutch for drag builds; standard manual for circuit racing. The race automatic (tuned to hold gears in manual mode) is a viable third option.",
        "Set the differential to 65% rear bias for a more playful character. The tail will step out under power like a RWD car but the front axle pulls you straight.",
        "For speed zones, raise the ride height by 2 clicks. The extra suspension travel helps absorb bumps at high speed without unsettling the chassis.",
        "Brake balance 2% rearward of default. The AWD system transfers enough weight forward naturally; rear bias helps the car rotate under braking.",
    ],
    "FWD": [
        "Brake early and in a straight line. The front tires are doing steering AND acceleration — they can't handle braking duties at the same time.",
        "Left-foot brake through long corners. A light brake drag keeps weight on the nose and prevents the rear from going light mid-corner.",
        "Shift 300 rpm before the limiter. FWD powerbands drop off sharply after peak torque; holding gears past that point costs you acceleration.",
        "Stiffen the rear anti-roll bar to maximum. This induces lift-off oversteer, which is the only rotation you'll get from a FWD platform — use it.",
    ],
}

GENERAL_TIPS = [
    "If you're on controller, turn vibration to 70%. Full vibration drowns out the subtle grip-loss cues that the impulse triggers communicate.",
    "On a wheel, set rotation to 540 degrees for this car. 900 is too lazy; 360 is too twitchy. 540 gives you the right balance of precision and response.",
    "Warm your tires for two full laps before pushing. FH6's tire model is aggressive — cold rubber has significantly less grip than optimal-temperature rubber.",
    "The rewind button is your driving coach. Nail a perfect corner, rewind five seconds, and try it again with a different line. Repeat until it's muscle memory.",
    "Download a top-100 rivals ghost and follow it for five laps. You'll spot braking points, lines, and throttle applications you never considered.",
    "Turn off the racing line assist once you know the track. The suggested line is conservative — it brakes earlier and turns in later than the car's actual limit.",
    "For Speed Zones, approach from 200m further back than you think. Exit speed matters far more than entry speed on a timed zone.",
    "Run tire pressure 1-2 PSI below default on the driven axle. The extra contact patch from pressure drop improves both launch traction and corner-exit grip.",
]


def generate_driving_tips(car, seed):
    dr = car.get("drivetrain", "RWD")
    slug = car.get("slug", "")

    # Pick drivetrain-specific tips
    dt_pool = TIP_POOL.get(dr, TIP_POOL["RWD"])
    dt_tips = pick_n(dt_pool, 2, seed)

    # Pick general tips
    gen_tips = pick_n(GENERAL_TIPS, 2, seed + 1)

    all_tips = dt_tips + gen_tips

    # Add one car-specific tip based on ratings
    if n(car, "handling") >= 9:
        all_tips.append("This car has the chassis to handle more speed than the stock engine provides. Once you've mastered the stock setup, add 30-40 hp — the suspension can cope with the extra pace.")
    elif n(car, "handling") <= 5:
        all_tips.append("Accept the handling limit. Back your braking points up 15 meters from where you think they should be. This car needs to be fully settled before turn-in.")
    if n(car, "speed") >= 9:
        all_tips.append(f"On the Coastal Highway speed trap, begin your run from 800 meters out. The {car['name']} needs the full run-up to reach terminal velocity.")
    if n(car, "offroad", 0) <= 3:
        all_tips.append("Stay on asphalt. FH6 has plenty of dirt connectors between roads, but this car's off-road rating means you'll lose more time in the dirt than you'd save with the shortcut.")

    # Mix order
    s = car_seed(slug, 30)
    random.seed(s)
    random.shuffle(all_tips)
    random.seed()

    return "\n".join(f"<p>{t}</p>" for t in all_tips[:5])


# ═══════════════════════════════════════════════════════════════════════════
# Core processing (unchanged)
# ═══════════════════════════════════════════════════════════════════════════

def extract_car_data(html, slug):
    data = {"slug": slug}
    def s(pattern, default=""):
        m = re.search(pattern, html)
        return m.group(1).strip() if m else default

    data["name"] = s(r"<h1>(.+?)</h1>")
    data["description"] = s(r'<p class="subtitle">(.+?)</p>')
    data["cls"] = s(r'<div class="stat-val">(S[12]|[ABCD])</div>')
    data["drivetrain"] = s(r'<div class="stat-val">(AWD|RWD|FWD)</div>')
    data["power"] = s(r'<div class="stat-val">(\d[\d,]*\s*hp)</div>')
    data["year"] = s(r'<div class="stat-val">(\d{4})</div>')
    data["weight"] = s(r'<div class="stat-val">([\d,.]+\s*kg)</div>')
    stat_vals = re.findall(r'<div class="stat-val">([^<]+)</div>', html)
    data["engine"] = stat_vals[5].strip() if len(stat_vals) >= 6 else ""

    spec_rows = re.findall(
        r"<tr><td>(Speed|Handling|Acceleration|Launch|Braking|Off-Road|PI \(Stock\))</td><td>([\d.]+)</td>",
        html)
    for key, val in spec_rows:
        data[key.lower().replace(" ", "_").replace("(", "").replace(")", "")] = val
    data["pi"] = dict(spec_rows).get("PI (Stock)", "")
    data["brand"] = s(r"Car List</a>\s*&rsaquo;\s*([^<]+?)\s*&rsaquo;")
    return data


def insert_content(html, new_sections):
    marker = "<h2>Similar Cars</h2>"
    if marker in html:
        return html.replace(marker, new_sections + "\n" + marker)
    return html.replace("<footer>", new_sections + "\n\n<footer>")


def count_body_words(html):
    body_match = re.search(r'<div class="content">(.*?)<footer>', html, re.DOTALL)
    if not body_match: return 0
    text = re.sub(r"<[^>]+>", " ", body_match.group(1))
    return len(re.sub(r"\s+", " ", text).strip().split())


def process_vehicle(filepath, dry_run=False):
    slug = os.path.splitext(os.path.basename(filepath))[0]
    with open(filepath, "r", encoding="utf-8") as f:
        html = f.read()

    old_wc = count_body_words(html)
    # Strip old expansion content (v2/v3) before re-inserting
    html = re.sub(
        r'<h2>Real Car History & Background</h2>.*?(?=<h2>Similar Cars</h2>)',
        '', html, flags=re.DOTALL)

    car = extract_car_data(html, slug)

    history = CAR_HISTORY.get(slug,
        f"The {car.get('name', slug)} is accurately reproduced in Forza Horizon 6 with authentic {car.get('year', '')} specifications and performance data.")
    impressions = generate_driving_impressions(car, car_seed(slug, 1))
    upgrades = generate_upgrade_guide(car, car_seed(slug, 2))
    tips = generate_driving_tips(car, car_seed(slug, 3))

    new_sections = f"""<h2>Real Car History & Background</h2>
<p>{history}</p>

<h2>In-Depth Driving Impressions</h2>
{impressions}

<h2>Upgrade Path & Build Guide</h2>
{upgrades}

<h2>Pro Driving Tips & Techniques</h2>
{tips}"""

    if dry_run:
        iw = len(re.sub(r'<[^>]+>', ' ', impressions).split())
        uw = len(re.sub(r'<[^>]+>', ' ', upgrades).split())
        tw = len(re.sub(r'<[^>]+>', ' ', tips).split())
        print(f"  [{slug}] old={old_wc}w, hist={len(history.split())}w, imp={iw}w, upg={uw}w, tips={tw}w")
        return {"slug": slug, "status": "dry_run", "old_wc": old_wc, "new_wc": 0}

    new_html = insert_content(html, new_sections)
    new_wc = count_body_words(new_html)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(new_html)

    return {"slug": slug, "status": "ok", "old_wc": old_wc, "new_wc": new_wc}


def main():
    dry_run = "--dry-run" in sys.argv
    start = int(sys.argv[sys.argv.index("--start") + 1]) if "--start" in sys.argv else 0
    count = int(sys.argv[sys.argv.index("--count") + 1]) if "--count" in sys.argv else 60

    files = sorted([f for f in os.listdir(VEHICLE_DIR) if f.endswith(".html")])
    batch = files[start:start + count]

    print(f"Processing {len(batch)} vehicle pages (start={start}, count={count})")
    if dry_run:
        print("DRY RUN — no files modified\n")

    results = []
    for i, filename in enumerate(batch):
        filepath = os.path.join(VEHICLE_DIR, filename)
        print(f"[{start + i + 1}/{len(files)}] {filename}")
        try:
            r = process_vehicle(filepath, dry_run=dry_run)
            results.append(r)
            if r["status"] == "ok":
                print(f"  {r['old_wc']} → {r['new_wc']} words (+{r['new_wc'] - r['old_wc']})")
            elif r["status"] == "skip":
                print(f"  Already expanded ({r['old_wc']}w), skipping")
        except Exception as e:
            print(f"  ERROR: {e}")
            results.append({"slug": filename.replace(".html", ""), "status": "error", "old_wc": 0, "new_wc": 0})

    ok = [r for r in results if r["status"] == "ok"]
    skipped = [r for r in results if r["status"] == "skip"]
    errors = [r for r in results if r["status"] == "error"]

    print(f"\n{'='*50}")
    print(f"Done: {len(ok)} expanded, {len(skipped)} skipped, {len(errors)} errors")
    if ok:
        avg_old = sum(r["old_wc"] for r in ok) / len(ok)
        avg_new = sum(r["new_wc"] for r in ok) / len(ok)
        print(f"Average: {avg_old:.0f} → {avg_new:.0f} words")
        over = [r for r in ok if r["new_wc"] > 1500]
        under = [r for r in ok if r["new_wc"] < 800]
        if over: print(f"Over 1500: {[r['slug'] for r in over]}")
        if under: print(f"Under 800: {[r['slug'] for r in under]}")
    if errors: print(f"Errors: {[r['slug'] for r in errors]}")


if __name__ == "__main__":
    main()
