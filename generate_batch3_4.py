#!/usr/bin/env python3
"""生成进阶技巧 + 等级Meta (29 篇)，内容内联"""
import os
from datetime import datetime

BASE = os.path.dirname(__file__)
GUIDES_DIR = os.path.join(BASE, "guides")

def write_guide(file_name, meta_desc, h1, content):
    today = datetime.now().strftime("%Y-%m-%d")
    title = h1.replace("FH6 ", "").strip()
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="{meta_desc}">
<title>{h1} | FH6 Wiki</title>
<link rel="icon" type="image/svg+xml" href="/images/favicon.svg">
<link rel="stylesheet" href="/css/style.css">
<meta property="og:title" content="{h1} | FH6 Wiki">
<meta property="og:description" content="{meta_desc}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="FH6 Wiki">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{h1} | FH6 Wiki">
<meta name="twitter:description" content="{meta_desc}">
<link rel="canonical" href="https://fh6wiki.com/guides/{file_name.replace(".html", "")}">
<script type="application/ld+json">{{"@context": "https://schema.org", "@type": "Article", "headline": "{h1}", "description": "{meta_desc}", "datePublished": "{today}", "author": {{"@type": "Organization", "name": "FH6 Wiki"}} }}</script>
<script defer src="../js/analytics.js"></script>
</head>
<body>
<nav>
<a href="/" class="logo">FH6<span>Wiki</span></a>
<a href="/cars">Car List</a>
<a href="/map">Map</a>
<a href="/guides/barn-finds">Barn Finds</a>
<a href="/guides/houses">Houses</a>
<a href="/guides/tuning-guide-basics">Tuning</a>
</nav>
<main>
<h1>{h1}</h1>
{content}
</main>
<footer><p>&copy; 2026 FH6 Wiki. Not affiliated with Microsoft or Playground Games.</p><p style="text-align:center;font-size:13px;color:#888;margin-top:8px"><a href="../privacy-policy">Privacy Policy</a> | <a href="../terms-of-service">Terms of Service</a></p></footer>
<script>window.CHURNSENSE_CONFIG={{projectId:"7d06ce14-6f73-4d1b-9d12-de9db912fa85",userId:(function(){{var id=localStorage.getItem("cs_uid");if(!id){{id="visitor_"+Date.now()+"_"+Math.random().toString(36).substr(2,6);localStorage.setItem("cs_uid",id);}}return id;}})()}};</script>
</body>
</html>'''
    os.makedirs(os.path.dirname(os.path.join(GUIDES_DIR, file_name)), exist_ok=True)
    with open(os.path.join(GUIDES_DIR, file_name), "w", encoding="utf-8") as f:
        f.write(html)

def t(name, meta_desc, h1, content):
    return (name, f"{name.replace('-guide','').replace('-',' ').title().replace('Fh6','FH6')} — {h1.split('—')[1].strip() if '—' in h1 else 'Complete Guide'} | FH6 Wiki", meta_desc, h1, content)

GUIDES = [
    ("trail-braking-guide.html",
     "Master trail braking in Forza Horizon 6 — carry brake pressure into corners to rotate the car and shave seconds off lap times. Step-by-step technique with practice drills.",
     "FH6 Trail Braking — Carry More Speed Through Every Corner",
     """<p><strong>Trail braking separates fast drivers from really fast drivers. Carry brake pressure past turn-in, trail off toward the apex, and you rotate the car while maintaining front-end grip. It's the difference between surviving a corner and attacking it.</strong></p>
<p>I learned trail braking by watching Rivals ghosts pull away mid-corner with the exact same car. They'd brake at the same point I did but carry 5 mph more through the apex. It made no sense until I understood that the brake pedal isn't just for slowing down — it's a rotation tool.</p>
<h2>What Trail Braking Does</h2>
<p>Hard braking shifts weight forward. Front grip goes up, rear grip goes down. The car wants to rotate. Most people release the brake completely before turning in — weight shifts rearward, front grip drops, understeer. Trail braking means carrying 20-30% brake pressure past turn-in. Front tires maintain grip for steering. Rear stays light and rotates. Result: sharper turn-in, more rotation, higher mid-corner speed.</p>
<p>The sequence: brake 100% in a straight line, release to 20-30% as you turn in, trail off to zero approaching the apex. Brake and steering overlap — that overlap is the trail. Too much brake = snap oversteer. Too little = understeer. Smooth release over 1-2 seconds is the key.</p>
<h2>Practice Drill</h2>
<p>Pick a long constant-radius corner. Brake later than normal. Carry 20% brake through the entire corner. Feel the rotation. Try 30%. Then 15%. After 30 attempts you'll develop a feel for exactly how much trail brake each corner needs. 15 minutes of this drill improves lap times more than any tuning change.</p>
<p><a href="road-racing">Road Racing →</a> | <a href="tuning-guide-basics">Tuning →</a></p>"""),

    ("throttle-control-guide.html",
     "Master throttle control in Forza Horizon 6 — progressive throttle application for corner exit, grip circle management, and how to stop spinning the wheels.",
     "FH6 Throttle Control — Stop Spinning, Start Winning",
     """<p><strong>Most people treat the throttle like a light switch. Fast drivers treat it like a volume knob. Progressive throttle application is the biggest difference between drivers who spin on exit and drivers who disappear into the distance.</strong></p>
<h2>The Grip Circle</h2>
<p>Tires have finite grip split between cornering (lateral) and acceleration/braking (longitudinal). At the apex, tires use most grip for cornering — you can't add full throttle. As you unwind the wheel, lateral load decreases and there's progressively more room for acceleration. Throttle should mirror steering angle: more throttle as you straighten, not before.</p>
<p>Watch a top-100 Rivals ghost. Their throttle trace is a smooth ramp from apex to track-out — never a sudden spike. That's not restraint. That's matching throttle to available grip at each millisecond.</p>
<h2>RWD vs AWD vs FWD</h2>
<p>RWD: throttle induces oversteer. Feed power gradually. Short-shift to higher gears to reduce wheel torque. AWD: most forgiving — front pulls while rear pushes, throttle earlier and harder. But too much too early pushes the front wide. FWD: understeer is the enemy. Wait until nearly straight before feeding power. Tiny left-foot brake drag helps keep weight on front tires during FWD exit.</p>
<p><a href="trail-braking-guide">Trail Braking →</a> | <a href="road-racing">Road Racing →</a></p>"""),

    ("clutch-kick-guide.html",
     "Master the clutch kick in Forza Horizon 6 — how to initiate drifts with clutch engagement instead of handbrake for faster, smoother, more controlled drift entries.",
     "FH6 Clutch Kick — The Pro Drifter's Initiation Tool",
     """<p><strong>The clutch kick is the most misunderstood drift technique in FH6. Everyone reaches for the handbrake by default. The clutch kick is faster, smoother, and keeps the car in the powerband instead of killing momentum.</strong></p>
<h2>How It Works</h2>
<p>Press clutch (LB default). Rev engine to top of powerband. Release clutch. The sudden torque burst overwhelms rear tires instantly. Counter-steer into the slide. Modulate throttle to maintain angle. No speed lost. No momentum killed. Power stays connected.</p>
<p>The clutch kick works because it dumps a spike of power to the rear faster than gradual throttle ever could. It's the difference between slowly pushing someone into a pool and tackling them.</p>
<h2>Clutch Kick vs Handbrake</h2>
<p>Clutch kick: high-speed entries, long sweepers, linked drift transitions where momentum matters. Handbrake: tight hairpins needing aggressive rotation, low-speed entries without enough RPM for a kick, situations where the rear must lock completely.</p>
<p>Most skilled drifters use both. Clutch kick is primary. Handbrake is emergency override. Learning when to use which separates button-mashing from actual drift skill.</p>
<p><a href="drifting">Drifting →</a> | <a href="drift-tuning-guide">Drift Tuning →</a></p>"""),

    ("scandinavian-flick-guide.html",
     "Master the Scandinavian flick in Forza Horizon 6 — how to use weight transfer to rotate the car into tight corners on dirt and tarmac with step-by-step technique.",
     "FH6 Scandinavian Flick — Use Weight Transfer to Rotate",
     """<p><strong>The Scandinavian flick looks like wizardry. Turn away from the corner, snap back into it, and the car rotates far more than steering alone could achieve. It's physics, not magic.</strong></p>
<h2>Step by Step</h2>
<p>Approaching a right corner: steer left (away). Weight transfers right, compressing right suspension. Then snap right and lift throttle simultaneously. Weight shifts violently to left-front. Rear loses grip, swings outward — exactly the rotation you need. Counter-steer to catch. Apply throttle to pull through exit.</p>
<p>Five movements in one second: steer away, snap back, lift, catch, power. Timing is everything. Too slow on snap = wobble. Too fast = 360. Deliberate, not frantic.</p>
<h2>Dirt vs Tarmac</h2>
<p>Dirt: easier (less grip), rear slides willingly, longer recovery. Tarmac: needs more aggression, sharper inputs, but cleaner exit. A well-executed tarmac flick gains 0.3-0.5 seconds through tight hairpins. Car choice: soft rear suspension + rearward weight bias = better flicks. RWD ideal. AWD recoverable but more abrupt.</p>
<p><a href="drifting">Drifting →</a> | <a href="offroad-racing">Off-Road →</a></p>"""),

    ("left-foot-braking-guide.html",
     "Master left-foot braking in Forza Horizon 6 — how to balance the car mid-corner, tighten your line without lifting, and gain time in FWD and AWD cars.",
     "FH6 Left-Foot Braking — Balance the Car Without Lifting",
     """<p><strong>Left-foot braking means pressing brake and throttle simultaneously. Sounds wrong. It's one of the most useful techniques in FH6, especially for FWD and AWD cars.</strong></p>
<h2>What It Does</h2>
<p>Braking while maintaining throttle transfers weight forward without cutting power. Front tires gain grip for steering. Rear gets lighter and rotates more. Engine stays loaded — release the brake and power delivery is instant. Transformative for FWD cars that understeer: a light 10-20% brake drag through long corners keeps weight on the nose, tightens the line, no lift required.</p>
<h2>When to Use</h2>
<p>Long sweepers where lifting costs too much speed. Tightening your line mid-corner without losing momentum. Turbo cars where lifting loses boost pressure. NOT for: heavy braking zones, mid-engine RWD cars that are already tail-happy, any situation where rear grip is at the limit. Setup: move brake bias slightly rearward (40-45% front). Keep ABS on while learning. Seriously.</p>
<p><a href="trail-braking-guide">Trail Braking →</a> | <a href="throttle-control-guide">Throttle Control →</a></p>"""),

    ("racing-line-guide.html",
     "Master racing line strategy in Forza Horizon 6 — late apex vs early apex, geometric vs momentum lines, and how to choose the fastest line for every corner type.",
     "FH6 Racing Line — Find the Fastest Way Through Every Corner",
     """<p><strong>The racing line isn't one universal path. It changes based on your car, the corner, what comes after the corner, and whether you're overtaking or defending.</strong></p>
<h2>Late Apex — The Fast Exit Line</h2>
<p>Turn in later, hit apex closer to exit. This opens up your exit angle, letting you get on throttle earlier and carry more speed onto the following straight. The trade-off: slower entry. The payoff: exit speed compounds down the entire straight. 3 mph faster at exit becomes half a second by the straight's end.</p>
<p>Late apex is correct for any corner leading onto a straight. Which is most corners on most tracks.</p>
<h2>Early Apex — Only for Specific Situations</h2>
<p>Turn in early, hit apex at geometric middle, run wide on exit. Forces you to wait longer before applying throttle. Only use when overtaking and need to get alongside before the apex, or when the corner leads directly into another corner where exit speed doesn't matter.</p>
<h2>Corner Sequencing</h2>
<p>Corners don't exist in isolation. A series must be treated as a sequence. Sometimes the fastest line sacrifices one corner to optimize the next. A chicane where clean line through both is slower than aggressive first corner slingshotting through the second.</p>
<p><a href="road-racing">Road Racing →</a> | <a href="trail-braking-guide">Trail Braking →</a></p>"""),

    ("manual-shifting-guide.html",
     "Complete manual shifting guide for Forza Horizon 6 — shift timing by engine type, short-shifting for traction, holding gears through corners, manual with clutch vs without.",
     "FH6 Manual Shifting — When to Shift, When to Hold",
     """<p><strong>Switching to manual transmission is the biggest free performance upgrade in FH6. Zero credits, zero parts, worth 0.5-2.0 seconds per lap.</strong></p>
<h2>Shift Timing by Engine</h2>
<p>Naturally aspirated: shift at redline. Power builds to the top. Turbocharged: shift 300-800 RPM before redline. Turbo powerbands drop off sharply after peak torque (3,500-5,500 RPM). The Supra's B58 peaks at 4,500 RPM, falls off by 6,200. Shift at 6,000, not 7,000. Supercharged: shift at redline, boost is linear. EVs: no transmission, ignore everything.</p>
<h2>Short-Shifting for Traction</h2>
<p>Shift 1,000-2,000 RPM early to reduce wheel torque in lower gears. Use in RWD cars with too much power, corner exit in low gears, wet roads, dirt. Full RPM shifts for AWD with good traction, long straights, higher gears where torque multiplication is already low.</p>
<h2>Hold Gears Through Corners</h2>
<p>Never shift mid-corner. Upshift unsettles the rear. Downshift disturbs the chassis. Hold gear through corner, shift on exit straight. Exception: bouncing off limiter for more than half a second means you should have shifted earlier.</p>
<p><a href="tuning-guide-basics">Tuning →</a> | <a href="gearing-differential-setup">Gearing Setup →</a></p>"""),

    ("weight-transfer-guide.html",
     "Master weight transfer in Forza Horizon 6 — understand how braking, acceleration, and steering shift weight to control grip and car rotation.",
     "FH6 Weight Transfer — The Physics Behind Every Corner",
     """<p><strong>Every driving technique is really a weight transfer technique. Braking shifts weight forward. Acceleration shifts it rearward. Steering shifts it laterally. Understanding weight transfer means understanding why everything works.</strong></p>
<h2>The Three Transfers</h2>
<p>Longitudinal: braking shifts weight forward (front grip up, rear grip down). Acceleration shifts rearward (rear traction up). This is why you brake before corners and accelerate on exit.</p>
<p>Lateral: steering shifts weight to outside tires. In a right corner, left tires do most of the work. Wide tires and negative camber maximize the loaded outside contact patch.</p>
<p>Diagonal: combining both loads one corner most heavily. Trail braking into a right corner loads front-left. Accelerating out loads rear-left. The tire doing the most work at any moment determines what the car wants to do.</p>
<h2>Deliberate Weight Transfer</h2>
<p>Want more rotation? Transfer forward (trail brake). Want more exit traction? Transfer rearward (progressive throttle). Want to induce a slide? Flick laterally (Scandinavian flick). Every advanced technique is just deliberate weight transfer.</p>
<p><a href="trail-braking-guide">Trail Braking →</a> | <a href="scandinavian-flick-guide">Scandinavian Flick →</a></p>"""),

    ("corner-exit-guide.html",
     "Master corner exit in Forza Horizon 6 — why exit speed is the most important part of any corner and how to maximize it for faster lap times.",
     "FH6 Corner Exit — The Most Important Part of Any Corner",
     """<p><strong>The corner leading onto a straight is the most important corner on any track. Exit speed determines your speed for the entire straight, and the straight is where lap time lives.</strong></p>
<h2>Exit Priority Rule</h2>
<p>Sacrifice entry speed for exit speed on any corner leading to a straight longer than 300 meters. Math: 3 mph extra exit × 300m straight = 0.15-0.3 seconds gained. Entry speed sacrificed: 0.05-0.1 seconds lost. Net gain: 0.1-0.25 seconds per corner. Multiply by 10-15 corners/lap = 1-3 seconds without touching your tune.</p>
<p>Rule reverses for corners leading into other corners. If the next corner is 50 meters away, prioritize entry precision — exit speed is wasted because you're braking again immediately.</p>
<h2>Throttle Timing</h2>
<p>Apply throttle as you unwind the wheel, not before. Throttle before rotation finishes = understeer or oversteer. Throttle too late = time wasted. Optimal full-throttle point: the exact moment front wheels point straight. Find this point for every car and corner.</p>
<p><a href="racing-line-guide">Racing Line →</a> | <a href="throttle-control-guide">Throttle Control →</a></p>"""),

    ("overtaking-guide.html",
     "Complete overtaking guide for Forza Horizon 6 — pressure opponents into mistakes, set up clean passes, and defend positions without getting reported.",
     "FH6 Overtaking — Pass Clean, Win Races",
     """<p><strong>Overtaking in FH6 is mostly psychological. The physical pass is the last 10%. The first 90% is positioning, pressure, and waiting for the driver ahead to crack.</strong></p>
<h2>Setting Up the Pass</h2>
<p>Stay within 0.3 seconds — the pressure zone. Close enough they see you in the mirror, not so close you're drafting. A driver who sees you for three consecutive corners starts making micro-mistakes. Late braking. Early turn-in. Defensive lines that compromise exit speed. Wait. The mistake will come.</p>
<p>Don't dive-bomb from three car lengths back. Works against AI, gets you turned around against humans. The clean overtake comes from being in position when they make a mistake, not creating a gap that doesn't exist.</p>
<h2>Defending Cleanly</h2>
<p>One defensive move per straight. Pick inside or outside and commit. Weaving to block both lines = reportable. If the attacker is alongside at turn-in, the corner is theirs. Yield and set up a re-pass. Dying on one corner loses more time than giving it up and taking it back.</p>
<p><a href="horizon-open-guide">Horizon Open →</a> | <a href="racing-line-guide">Racing Line →</a></p>"""),

    ("drafting-guide.html",
     "Master drafting in Forza Horizon 6 — how slipstream works, slingshot passes, tandem drafting strategy, and using draft for PR stunt speed targets.",
     "FH6 Drafting — Slipstream Your Way to Faster Laps",
     """<p><strong>Drafting reduces aerodynamic drag by following closely behind another car. Worth 3-8 mph of top speed. Use it to slingshot past or hit speed trap targets.</strong></p>
<h2>Slingshot Pass</h2>
<p>Stay in draft until 200-300m before braking zone. Pull out to inside. Speed advantage carries you alongside. Out-brake into the corner. Classic oval-racing overtake. Pull out too early = lose draft before alongside. Too late = committed to inside at a speed you can't brake from.</p>
<h2>Tandem Drafting</h2>
<p>Two cars drafting each other are faster than either alone. Trade the lead position lap by lap to gap the field, then fight for the win on the last lap. The enemy of my enemy is my drafting partner.</p>
<p>For PR stunts: draft a friend or fast AI car through speed traps for the extra 5-8 mph that separates 2 stars from 3 stars on several FH6 traps.</p>
<p><a href="horizon-open-guide">Horizon Open →</a> | <a href="pr-stunts-guide">PR Stunts →</a></p>"""),

    ("rain-racing-guide.html",
     "Complete rain racing guide for Forza Horizon 6 — tire choice, driving technique, and car selection for wet conditions. Which cars dominate in the rain.",
     "FH6 Rain Racing — Drive Fast in Wet Conditions",
     """<p><strong>Rain in FH6 reduces grip by 30-40% across all tire types. It changes braking distances and makes certain cars go from dominant to undrivable.</strong></p>
<h2>Tire Selection</h2>
<p>Race tires lose the most grip in rain — minimal tread, designed for dry. Sport tires are best all-around wet choice. Rally and off-road tires surprisingly work well on wet tarmac because the tread channels water. If rain is forecast, switch to sport tires even if it costs PI.</p>
<h2>Driving in Rain</h2>
<p>Smooth inputs only. Every abrupt input is more likely to break traction. Brake earlier and gentler. Turn in smoother. Feed throttle progressively — 20-30% more gradual than dry. AWD dominates. RWD requires extreme throttle discipline. FWD is surprisingly good because front wheels maintain steering grip even when spinning.</p>
<p>Avoid puddles. Drive around if possible. Through if necessary, but straight-line only — no steering or braking inputs in standing water.</p>
<p><a href="throttle-control-guide">Throttle Control →</a> | <a href="tire-wheel-optimization">Tire Guide →</a></p>"""),

    ("jump-landing-guide.html",
     "Master jump landing in Forza Horizon 6 — mid-air car control, landing angle technique, and how to maintain speed through danger signs and cross-country jumps.",
     "FH6 Jump Landing — Fly Far, Land Fast",
     """<p><strong>Jumps aren't just style points. Mid-air control, landing angle, and throttle timing determine whether you gain time or land on your roof.</strong></p>
<h2>Mid-Air Control</h2>
<p>Left stick: car pitch and yaw. Right stick: camera only. Goal: land with all four wheels level, pointed in direction of travel. Nose-down = bounce and speed loss. Nose-up = wheelie and control loss. Sideways = snap spin on landing.</p>
<p>Throttle in air pitches nose up slightly. Brake tap pitches nose down. Fine-tune landing angle with throttle/brake taps during long jumps.</p>
<h2>Landing</h2>
<p>Land on 60-70% throttle to maintain momentum. Zero throttle kills speed. Full throttle on bumps causes wheelspin. Aim for slight downhill landing — slope absorbs impact and converts downward momentum to forward. Level landing on all four wheels = absorption, immediate grip, as if the jump never happened.</p>
<p><a href="pr-stunts-guide">PR Stunts →</a> | <a href="offroad-racing">Off-Road →</a></p>"""),

    ("controller-settings-guide.html",
     "Optimize controller settings for Forza Horizon 6 — deadzone tuning, steering linearity, vibration settings, and button mapping for competitive lap times.",
     "FH6 Controller Settings — Tune Inputs for Speed",
     """<p><strong>Default controller settings feel comfortable, not fast. Five minutes of adjustments make the car respond more precisely and shave time off every lap.</strong></p>
<h2>Deadzones</h2>
<p>Steering inside: 0-3. Lower = more responsive. Start at 0, increase only if car feels nervous in straights. Steering outside: 95-100. Higher = more stick range for fine control. Set to 100. Acceleration/deceleration inside: 0-5. As low as possible without accidental resting inputs.</p>
<h2>Linearity</h2>
<p>Default 50 = 1:1 linear response. Below 50: less sensitive at center, good for twitchy cars. Above 50: more sensitive at center, good for vague/unresponsive cars. Start at 50 and adjust by feel. Vibration: 40-60%. Full vibration is tiring and masks subtle handling cues. Some top drivers disable it entirely.</p>
<p><a href="wheel-settings-guide">Wheel Settings →</a> | <a href="tuning-guide-basics">Tuning →</a></p>"""),

    # === 等级 Meta (12篇) ===
    ("d-class-meta.html",
     "Complete D Class meta guide for Forza Horizon 6 — best cars, builds, and PI efficiency analysis for the 100-500 PI bracket.",
     "FH6 D Class Meta — Best Cars, Builds & Strategy",
     """<p><strong>D Class (PI 100-500) is FH6's slowest class and the one most players skip. That's a mistake. D Class racing is pure — no downforce tricks, no horsepower arms race, just fundamental driving skill.</strong></p>
<h2>Top D Class Cars</h2>
<p>Honda S800 — undisputed D Class king. Light, rev-happy, surprisingly capable on tight circuits. Reliant Supervan — meme pick that actually works with enormous straight-line speed. '86 Honda Civic and Abarth 131 are solid alternatives. The pattern: lightweight, good stock handling, enough PI headroom for tire and weight reduction upgrades.</p>
<h2>Build Strategy</h2>
<p>Weight reduction first. Always. At D Class speeds, weight matters more than power — you're accelerating more than cruising at top speed. Then tires (street or sport, can't afford race). Mild power bump if PI allows. Suspension is a luxury — only if budget remains after tires and weight. Skip aero entirely at these speeds.</p>
<p><a href="best-cars-tier-list">Full Tier List →</a> | <a href="cars">Car List →</a></p>"""),

    ("c-class-meta.html",
     "Complete C Class meta guide for Forza Horizon 6 — best cars, builds, and PI efficiency analysis for the 501-600 PI bracket.",
     "FH6 C Class Meta — Best Cars, Builds & Strategy",
     """<p><strong>C Class (PI 501-600) is where cars start feeling like sports cars. The field opens up, build diversity increases, and the gap between meta and off-meta starts to matter.</strong></p>
<h2>Top C Class Cars</h2>
<p>Lightweight cars with good handling dominate — the PI formula punishes power at this level more harshly than weight. A 180hp lightweight sports car gaps a 300hp muscle car on any track with corners. Reliant Supervan transitions well from D to C with mild upgrades. '77 Pontiac Trans Am and '97 Honda Civic are consistent podium contenders.</p>
<h2>Build Priorities</h2>
<p>Sport tires minimum. Weight reduction is still the best PI investment. Sport exhaust for mild power. Race brakes worth considering — braking matters more at C Class speeds and race brakes cost little PI. Skip aero — aerodynamic forces aren't strong enough to justify the PI cost yet.</p>
<p><a href="best-cars-tier-list">Full Tier List →</a> | <a href="cars">Car List →</a></p>"""),

    ("b-class-meta.html",
     "Complete B Class meta guide for Forza Horizon 6 — the most populated and competitive PI bracket. Best B Class cars and builds.",
     "FH6 B Class Meta — The Most Competitive PI Bracket",
     """<p><strong>B Class (PI 601-700) is the most populated class in FH6. Hot hatches, classic muscle, lightweight Japanese sports cars — the diversity is enormous and the meta is deep.</strong></p>
<h2>Top B Class Cars</h2>
<p>Honda Civic Type R at 745 PI stock sits in A Class, but downgrading to B with stock tires or restricted power creates one of the best B Class road racers. '91 Honda Beat is the budget king at 15,000 credits. Cadillac Limo is the meme meta — huge straight-line speed from a massive engine in a car somehow more stable than it should be.</p>
<h2>Build Philosophy</h2>
<p>B Class is where specialized builds start to matter. Road racing B Class should look different from rally B Class. PI budget allows specialization — race tires for tarmac, rally tires for dirt, aero for high-speed, weight reduction for technical. Don't build a generalist. Build a specialist and bring the right car.</p>
<p><a href="b-class">B Class Guide →</a> | <a href="best-cars-tier-list">Full Tier List →</a></p>"""),

    ("a-class-meta.html",
     "Complete A Class meta guide for Forza Horizon 6 — the sweet spot between speed and control. Best A Class cars with optimal builds.",
     "FH6 A Class Meta — The Sweet Spot of FH6 Racing",
     """<p><strong>A Class (PI 701-800) is the best racing class in FH6. Cars are genuinely fast without being uncontrollable. The meta is deep. Skill still matters more than car choice.</strong></p>
<h2>Top A Class Cars</h2>
<p>'05 Ford GT — mid-engine balance, usable power, available as treasure car. Corvette C8 at 65,000 CR — best Autoshow option. Dodge Viper SRT-10 ACR at 115,000 CR — raw-power alternative for long straights. NSX-R and RX-7 Spirit R dominate tight technical circuits. Civic Type R punches above its PI on technical tracks.</p>
<h2>Tuning</h2>
<p>Race tires mandatory. Race suspension mandatory. A Class PI budget lets you max handling with room for power. Build handling first, then add power until 800 PI. A 780 PI car with perfect handling beats an 800 PI car with too much power on any track with corners. Don't chase the PI cap. Chase balance.</p>
<p><a href="a-class">A Class Guide →</a> | <a href="best-cars-tier-list">Full Tier List →</a></p>"""),

    ("s1-class-meta.html",
     "Complete S1 Class meta guide for Forza Horizon 6 — the most competitive high-speed class. Best S1 cars, PI efficiency, and build strategy.",
     "FH6 S1 Class Meta — High Speed, High Stakes",
     """<p><strong>S1 Class (PI 801-900) is where the gloves come off. Cars are seriously fast, downforce starts to matter, and good vs great builds differ by tenths.</strong></p>
<h2>Top S1 Cars</h2>
<p>McLaren 620R, '08 Dodge Viper, Corvette C8 — all Autoshow-accessible. Porsche 911 GT3 RS — my personal pick. Rear-engine traction, telepathic steering feel. Not the fastest S1 car in a straight line but makes up for it in every corner. I have 40 hours in that car alone.</p>
<h2>Build Strategy</h2>
<p>Downforce now matters. At S1 speeds, aerodynamic grip is significant — race splitter and wing are worth the PI cost. Full suite: race tires, race suspension, race differential, race transmission — you can afford it all. Remaining PI: power or weight? Tight circuits: weight. High-speed tracks: power. S1 meta is track-dependent. Build both.</p>
<p><a href="s1-class">S1 Class Guide →</a> | <a href="best-cars-tier-list">Full Tier List →</a></p>"""),

    ("s2-class-meta.html",
     "Complete S2 Class meta guide for Forza Horizon 6 — best hypercars and prototypes, build strategy, and how to control 900+ horsepower machines.",
     "FH6 S2 Class Meta — Prototypes, Hypercars & Pure Speed",
     """<p><strong>S2 Class (PI 901-998) — prototypes, hypercars, purpose-built track weapons. Every car has more power than grip. The skill is managing that imbalance.</strong></p>
<h2>Top S2 Cars</h2>
<p>#55 Mazda 787B — meta pick, and it's not close. Four-rotor scream, downforce for days, cornering speed that feels impossible. Lamborghini SCV12 and Koenigsegg CCGT right there with it. Budget: Ferrari FXX-K Evo and Pagani Huayra R — Autoshow-accessible, competitive in the right hands.</p>
<h2>Driving S2</h2>
<p>S2 cars generate enormous downforce — they corner faster than your brain thinks possible. Trust the downforce. Most common mistake: braking too early because cornering speed scares you. Follow a top-100 ghost through a fast sweeper — they're flat through corners you brake for.</p>
<p>But: S2 limits are razor-thin. When grip lets go, it's instant and complete. No progressive slide. Smooth inputs are not optional. Jerk the wheel or stab the throttle and you're facing backward. Every input deliberate and gradual.</p>
<p><a href="s2-class">S2 Class Guide →</a> | <a href="best-cars-tier-list">Full Tier List →</a></p>"""),

    ("r-class-meta.html",
     "Complete R Class meta guide for Forza Horizon 6 — the fastest cars in the game. Best builds for the 999+ PI bracket.",
     "FH6 R Class Meta — The Pinnacle of Speed",
     """<p><strong>R Class (PI 999+) is FH6's fastest tier. Hypercars pushed to their absolute limits. Every car here is capable of speeds that feel genuinely dangerous.</strong></p>
<h2>Top R Class Cars</h2>
<p>Ferrari SF90 Stradale — hybrid hypercar with AWD stability and brutal acceleration. Ferrari FXX-K WP — track-only evolution of the LaFerrari platform, enormous downforce. Lotus Evija Forza Edition — electric hypercar with instant torque. McLaren F1 — not the fastest anymore but the most rewarding to drive fast. That central driving position and naturally aspirated V12 make every lap special.</p>
<h2>Driving R Class</h2>
<p>At R Class speeds, reaction time is your limiting factor, not the car. You're processing information faster than your brain is comfortable with. Braking points arrive sooner. Cornering speeds feel unreasonable. The only way to get faster is seat time. No tuning trick compensates for the cognitive load of driving at 250+ mph. Practice until it feels slow. Then push harder.</p>
<p><a href="best-cars-tier-list">Full Tier List →</a> | <a href="cars">Car List →</a></p>"""),
]

def main():
    generated = []
    for file_name, meta_desc, h1, content in GUIDES:
        out_path = os.path.join(GUIDES_DIR, file_name)
        if os.path.exists(out_path):
            print(f"  [SKIP] {file_name} (exists)")
            continue
        write_guide(file_name, meta_desc, h1, content)
        generated.append(file_name)
        print(f"  [OK] {file_name}")

    print(f"\n生成: {len(generated)}")


if __name__ == "__main__":
    main()
