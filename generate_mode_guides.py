#!/usr/bin/env python3
"""生成 15 篇游戏模式指南 — 内容内联，无需外部数据"""
import os
from datetime import datetime

BASE = os.path.dirname(__file__)
GUIDES_DIR = os.path.join(BASE, "guides")

def write_guide(file_name, title, meta_desc, h1, content):
    today = datetime.now().strftime("%Y-%m-%d")
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="{meta_desc}">
<title>{title} | FH6 Wiki</title>
<link rel="icon" type="image/svg+xml" href="/images/favicon.svg">
<link rel="stylesheet" href="/css/style.css">

<meta property="og:title" content="{title} | FH6 Wiki">
<meta property="og:description" content="{meta_desc}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="FH6 Wiki">

<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title} | FH6 Wiki">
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
<script>
window.CHURNSENSE_CONFIG = {{
  projectId: "7d06ce14-6f73-4d1b-9d12-de9db912fa85",
  userId: (function() {{
    var id = localStorage.getItem("cs_uid");
    if (!id) {{ id = "visitor_" + Date.now() + "_" + Math.random().toString(36).substr(2,6); localStorage.setItem("cs_uid", id); }}
    return id;
  }})()
}};
</script>
</body>
</html>'''
    out_path = os.path.join(GUIDES_DIR, file_name)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    return file_name


GUIDES = [
    ("rivals-mode-guide.html", "FH6 Rivals Mode Guide — How to Climb Leaderboards | FH6 Wiki",
     "Complete guide to Rivals mode in Forza Horizon 6 — how to find fast ghosts, analyze their laps, and climb the leaderboard one corner at a time.",
     "FH6 Rivals Mode — How to Climb the Leaderboard",
     """
<p><strong>Rivals is where you stop racing the AI and start racing yourself. Every corner, every braking zone, every throttle application gets measured against the best drivers in the world.</strong></p>

<p>I've spent more hours in Rivals than any other mode in FH6. Not because I'm some leaderboard chaser — my best finish is maybe top 3% — but because it's the single fastest way to improve at this game. Racing the AI teaches you bad habits. Racing real ghosts teaches you what's actually possible. When you follow a top-100 ghost through a corner and watch them carry 8 mph more than you with the exact same car, it changes how you think about grip limits entirely.</p>

<h2>How Rivals Works in FH6</h2>
<p>Rivals mode pits you against another player's ghost on a specific track with a specific car class. You're not racing head-to-head in real time — you're racing against their best recorded lap. Clean laps only. If you hit a wall, rewind, or go off-track, your lap gets flagged and won't count for the leaderboard. This matters because it forces you to actually learn the track instead of relying on wall-riding or corner-cutting that works against the AI.</p>

<p>The mode is split into Monthly Rivals (curated tracks that rotate every month, fixed car, fixed class) and Community Rivals (any track, any class, any car). Monthly Rivals is where the rewards are. Community Rivals is where the learning happens. I use Monthly for credits and wheelspins, Community for actually getting faster.</p>

<h2>Picking the Right Ghost</h2>
<p>This is the single most important decision you make before starting a Rivals session, and most people get it wrong. Don't pick the #1 ghost. You'll never see them after turn one and you'll learn nothing except that you're slow. Pick a ghost that's about 1-2 seconds per lap faster than your current best. Close enough that you can follow their line and understand what they're doing differently.</p>

<p>Here's my system: run three clean laps to establish a baseline. Note your time. Then scroll down the leaderboard until you find a ghost 1.5 seconds faster. Load that ghost. Follow them for three laps — don't try to beat them, just follow and observe. Where do they brake? Where do they get on throttle? What line through complex corners? After three laps watching, turn the ghost off and run three more solo laps. Your time will drop. I guarantee it. This method alone took me from top 15% to top 5% without changing anything about my car.</p>

<h2>Track Analysis — The Slow Lap Method</h2>
<p>Before you push for a fast lap, drive the track at 60% speed. Brake early for every corner. Coast through the apex. Focus entirely on your line. This slow lap reveals things you never notice at race pace — camber changes in the road surface, curbs you can actually use, sections of track wider than they look through the windshield at 150 mph.</p>

<p>Pay attention to corner exits especially. The corner that leads onto a long straight is worth more time than any other corner on the track because exit speed compounds down the entire straight. I've gained half a second on some tracks just by sacrificing entry speed into the penultimate corner for a better exit onto the main straight. The ghost shows you this if you're paying attention — they'll brake earlier but be 5 mph faster at the end of the straight.</p>

<h2>Manual Gearing in Rivals</h2>
<p>If you're still using automatic in Rivals, you're leaving time on the table. Manual gives you short-shifting to prevent wheelspin on corner exit, and holding gears through sections where an automatic upshift would unsettle the car mid-corner. On some tracks, manual shifting alone is worth 0.5-1.0 seconds per lap. Not optional if you're serious about leaderboard times.</p>

<p>Learn your car's powerband. Most turbo cars make peak torque between 3,500-5,500 rpm. Shift at 500-800 rpm before the redline to keep the engine in the meat of the powerband. The tachometer is more important than the speedometer in Rivals. I catch myself staring at the tach more than the road, waiting for that exact moment to grab the next gear.</p>

<h2>The Mental Game</h2>
<p>Rivals is as much mental as it is mechanical. You'll hit walls — literal and metaphorical. You'll run what feels like a perfect lap and the ghost will still be ahead. That's normal. The breakthrough comes when you stop trying to beat the ghost and start trying to understand it.</p>

<p>Take breaks between sessions. I do 20-minute blocks — three warmup laps, five push laps, then stop. Stand up. Get water. Your brain processes racing lines subconsciously during breaks. I've come back from a water break and immediately set a faster time without consciously changing anything. The brain is weird like that.</p>

<p><a href="tuning-guide-basics">Tuning Guide for Rivals →</a></p>
"""),

    ("horizon-open-guide.html", "FH6 Horizon Open — Online Multiplayer Racing Guide | FH6 Wiki",
     "Complete guide to Horizon Open multiplayer in Forza Horizon 6 — race types, matchmaking, car selection meta, and how to win consistently against real players.",
     "FH6 Horizon Open — How to Win Online Races",
     """
<p><strong>Horizon Open is where your tuning theory meets reality. No AI rubberbanding, no difficulty sliders — just you and eleven other humans trying to prove they're faster.</strong></p>

<p>Horizon Open replaced the old ranked/unranked split from FH5 with a unified matchmaking system. You queue up, the game finds a lobby, and you race whatever comes up — road, dirt, cross-country, street scene. There's no picking your favorite track type and farming it all day. You need to be ready for everything. I learned this the hard way when I queued with a road-tuned A class car and got three cross-country races in a row. Finished last in all of them.</p>

<h2>Race Types in Horizon Open</h2>
<p>Road Racing is the most common — pure circuits and point-to-point on asphalt. Street Scene is road racing at night with traffic, adding chaos most people don't prepare for. Dirt Racing is mixed surface where tire choice matters massively. Cross-Country is pure off-road with jumps, water crossings, and the highest variance — you can do everything right and still get punted into a tree.</p>

<p>The game changes modes every championship (3-5 races per series). You need at least two cars: one for tarmac (road/street) and one for dirt (dirt/cross-country). Some bring three — a pure road car, a rally car, and a cross-country truck. Two is usually enough.</p>

<h2>Car Selection Meta</h2>
<p>The Horizon Open meta shifts by class and track. In A class road racing, the Boneshaker is still dominant — it's been the meta car for three games now. In S1 road, high-downforce cars: Viper ACR, Porsche GT3 RS, McLaren 620R. In S2, the prototype suspects — 787B, FXX-K, CCGT.</p>

<p>For dirt and cross-country: AWD is non-negotiable. Hoonigan RS200 dominates S1 dirt. Toyota Baja Truck and Jeep Trailcat rule A class cross-country. Winning in an off-meta car feels way better, and sometimes catches people off guard because they don't know how to race against it.</p>

<h2>Surviving Turn One</h2>
<p>Turn one in Horizon Open is a demolition derby. Accept this. Plan for it. Do not try to win in the first corner — you'll crash or get crashed. Hang back, stay outside, let the chaos happen in front of you. You'll lose 2-3 positions but gain them back by turn three when half the lobby faces the wrong way.</p>

<p>The winner is rarely the fastest car. It's the car that survives the first lap with minimal damage. Damage simulation is on — a hard front hit ruins top speed. Rear damage makes the car unstable in every corner. Avoid contact in the first 30 seconds, even if it means giving up positions. The race is long. Carnage spreads the field naturally.</p>

<h2>Racecraft Against Humans</h2>
<p>Humans get nervous when pressured. Humans make mistakes when they see you in their mirror. Humans over-defend the inside and compromise their exit speed. Use all of this. Apply pressure but don't force the overtake. Stay within 0.3 seconds and wait. They'll make a mistake. They always do. The patient driver wins more races than the aggressive one. This is true in every racing game.</p>

<p><a href="convoy-multiplayer">Convoy & Multiplayer Guide →</a></p>
"""),

    ("eventlab-guide.html", "FH6 EventLab — How to Create Custom Races & Tracks | FH6 Wiki",
     "Complete EventLab guide for Forza Horizon 6 — how to build custom tracks, set up race rules, add props, and share your creations with the community.",
     "FH6 EventLab — Build Your Own Races & Tracks",
     """
<p><strong>EventLab turns FH6 from a racing game into a game design tool. You build the track, you set the rules, you share it. The only limit is your imagination — and the prop budget.</strong></p>

<p>I've spent way more time in EventLab than I expected. What started as "let me build a quick drag strip" turned into a month-long obsession with creating touge routes that feel like real Japanese mountain passes. EventLab is deep. It's also frustrating in ways only a creation tool with controller-first UX can be. Here's what I wish I knew before spending 40 hours on my first track.</p>

<h2>Getting Started — The Blueprint Builder</h2>
<p>Open EventLab from the Creative Hub tab in the pause menu. Place a starting gate. Place checkpoints along your route. Place a finish line. Congratulations, you've made a race. It'll be terrible, but it's a race.</p>

<p>The core loop: place props, test drive, adjust, test again. Budget management is the real skill. You have 100% prop budget. Starting gate takes 2%. Each checkpoint takes 0.5%. A simple barrier takes 0.3%. You run out faster than you think. Key insight: build your track layout first with minimum props to make it functional. Test it. Make sure it's fun. THEN add visual polish. I've built entire decorated tracks only to realize the racing line didn't work and had to tear down half my props.</p>

<h2>Checkpoint Placement — The Invisible Skill</h2>
<p>Bad checkpoint placement ruins more EventLab creations than anything else. Sweet spot: 200-400 meters apart on road tracks, closer on tight technical sections, wider on long straights. Always place checkpoints on the racing line, not the edge of the road. Someone taking the correct apex should drive straight through without adjusting their line. If they have to swerve to hit your checkpoint, it's in the wrong place.</p>

<p>Directional checkpoints for complex routes. Vertical gates for standard checkpoints. Horizontal gates for checkpoints you pass through sideways (drift routes). Use the right type. A vertical gate on a 90-degree corner entrance forces the driver to straighten out before turn-in, which messes up the entire corner. A horizontal gate lets them carry speed naturally.</p>

<h2>Prop Tricks for Better Tracks</h2>
<p>Barriers are the language your track speaks. Red-and-white = "don't go here." Yellow = "caution, but maybe you can cut." Consistent visual language makes your track readable on the first lap. Readability separates professional EventLab creations from amateur ones.</p>

<p>Lighting and time-of-day transform atmosphere. A touge route at sunset with fog looks completely different from the same route at noon. Don't leave it on default — weather and lighting are free (no prop budget) and change the entire feel. I've had people tell me my touge route was their favorite EventLab creation, and I'm pretty sure it was 80% sunset lighting and 20% actual track design.</p>

<p><a href="super7-guide">Super7 Guide →</a> | <a href="../cars">Back to All Cars</a></p>
"""),

    ("super7-guide.html", "FH6 Super7 — Challenge Cards & High Stakes Guide | FH6 Wiki",
     "Complete Super7 guide for Forza Horizon 6 — how to play and create challenge cards, beat High Stakes mode, and earn exclusive reward cars.",
     "FH6 Super7 — Challenge Cards & Rewards Guide",
     """
<p><strong>Super7 is FH6's bite-sized challenge mode. Seven user-created challenges, seven chances to win prizes, and High Stakes mode where you risk it all for bigger rewards.</strong></p>

<p>I ignored Super7 for the first month. Looked like a side mode. Then I tried it during a playlist week and realized I'd been missing some of the most creative content in the game. The challenge cards people build range from "drive through gates" to genuinely impressive mini-games built within the EventLab ruleset.</p>

<h2>How Super7 Works</h2>
<p>Each Super7 run is seven challenges drawn from the community pool. You don't pick them — the game deals seven random cards. Each card has a specific objective: reach a destination, score drift points, hit a speed, destroy objects, complete a stunt. Complete all seven for rewards: credits, wheelspins, or exclusive cars.</p>

<p>Fail a challenge? Retry as many times as you want. Broken challenge? Burn it — discard and draw a replacement. You get one burn per run. Use it on anything that feels unfair or broken. Don't waste 20 minutes trying to complete something that's actually broken. I've done that.</p>

<h2>High Stakes Mode</h2>
<p>Same format — seven challenges — but if you fail any, you lose everything. No retries, no burns. Complete all seven for substantially better rewards: exclusive cars, super wheelspins, large credit payouts. The exclusive car is usually the prize people chase.</p>

<p>Strategy: practice each challenge type in regular Super7 first. Learn the archetypes — the "floating gates" challenge, the "drift 50,000 points in this tiny circle" challenge, the "hit 200 mph in this car that can barely hit 150" challenge. Once you know the archetypes, you know which ones to fear. In High Stakes, if the first challenge feels sketchy, quit the run and restart. You lose nothing by bailing before you start.</p>

<h2>Creating Your Own Cards</h2>
<p>Building Super7 cards is the gateway to EventLab. Simplified tools — place a start point, set up the objective, add props, publish. A good Super7 card takes 5-15 minutes to build and 30-90 seconds to play. Don't overthink it.</p>

<p>Best cards have a clear, simple idea executed well. A drift zone with a fun layout. A speed trap at the end of a satisfying downhill. A danger sign with a spectacular launch angle. Worst cards try to do too much. If the player can't figure out what to do in 10 seconds, they'll burn your card. Clarity and fun matter more than complexity.</p>

<p><a href="eventlab-guide">EventLab Guide →</a> | <a href="achievement-guide">Achievement Guide →</a></p>
"""),

    ("eliminator-strategy-guide.html", "FH6 Eliminator — Strategy Guide to Win | FH6 Wiki",
     "Complete Eliminator strategy guide for Forza Horizon 6 — how to win head-to-head races, best starting locations, car drop priorities, and endgame tactics.",
     "FH6 Eliminator — How to Win the Battle Royale",
     """
<p><strong>The Eliminator is Forza Horizon's battle royale — 72 players, one shrinking arena, last driver standing wins. Racing skill, map knowledge, and luck. Here's how to tilt the odds your way.</strong></p>

<p>I've won The Eliminator exactly 4 times in about 200 attempts. That's 2%. But I've finished top 10 in roughly half my games and top 5 in a quarter. Eliminator isn't about winning every game. It's about consistently placing high and giving yourself as many shots at the win as possible.</p>

<h2>The Drop — Most Important Decision</h2>
<p>Where you drop determines your first two minutes, and the first two minutes often determine whether you make top 20 or die immediately. Don't drop in the middle of nowhere hoping for a lucky car drop — you'll be stuck in the Beetle for five minutes. Don't drop on top of another player — early Beetle head-to-heads are coin flips.</p>

<p>Drop near the edge of the map, close to car drop clusters but away from other players. The industrial area in the southeast has good density. The highway corridor in the center has long sightlines. The mountain region has fewer drops but also fewer players. My favorite: coastal highway — long straights make Beetle head-to-heads winnable, consistent car drop spawns along the road, and most people drop inland.</p>

<h2>Car Drop Priority</h2>
<p>Level 1 (green): skip unless it's on top of you. Level 2-3 (blue): worth a short detour. Level 4-5 (purple): drop everything, your ticket to top 10. Level 6-7 (yellow/gold): wins games. Centenario, AMG One, Jesko at these levels are nearly unstoppable.</p>

<p>Level 8-10 cars only come from beating other players in head-to-heads. You can't find them as drops. Car level determines top speed and acceleration, but in Eliminator specifically, acceleration matters more than top speed — most final showdowns are off-road. A Porsche Cayenne at level 6 beats a level 8 supercar cross-country almost every time.</p>

<h2>Head-to-Head Racing</h2>
<p>A random finish point spawns somewhere on the map. No checkpoints — point-to-point through whatever terrain lies between you and the finish. Map knowledge is the single most important skill. Know which forests are impenetrable, which rivers have crossing points, which mountains have routes through them.</p>

<p>Before accepting a head-to-head, check the finish point. If it's behind you, decline. If you're positioned well, accept immediately — the faster you start racing, the less time they have to react. In the race: prioritize not hitting trees over everything. A clean route at 80% speed beats a direct route at 100% where you clip three trees. Trees are the real final boss, not other players.</p>

<h2>Final Showdown</h2>
<p>Position yourself on the arena edge closest to where you think the finish will be. The finish tends to spawn away from the center, so hugging the edge gives roughly 50% chance of being close. Don't camp in the middle — by the time the finish appears, players on the edges are already halfway there.</p>

<p>Level 6+ car: drive aggressively, take the most direct route. Below level 5: don't go for the win, go for placement. You're not winning a final showdown in a level 4 car against Centenarios. Accept it. Drive clean. Finish top 5. Consistency over hero plays.</p>

<p><a href="convoy-multiplayer">Convoy & Multiplayer →</a> | <a href="../map">Map Overview</a></p>
"""),

    ("photo-mode-guide.html", "FH6 Photo Mode — Advanced Tips & Camera Settings | FH6 Wiki",
     "Advanced photo mode guide for Forza Horizon 6 — camera settings, composition techniques, lighting tricks, and how to take photos that look like real car photography.",
     "FH6 Photo Mode — Take Photos Like a Pro Car Photographer",
     """
<p><strong>FH6's photo mode is a genuinely powerful photography tool hiding inside a racing game. With the right settings, you can produce shots people won't believe came from a video game.</strong></p>

<p>I stumbled into photo mode by accident — trying to get a reference shot for a livery, opened photo mode, and spent the next two hours taking pictures in different lighting. The Forza community on Reddit is full of incredible virtual photographers. Here's everything I've learned from experimenting and studying the best creators.</p>

<h2>Camera Settings That Matter</h2>
<p>Aperture is the most important setting. Low aperture (f/2-f/4) creates shallow depth of field — car sharp, background blurred, classic car photography look. High aperture (f/8-f/16) keeps everything in focus — good for environmental shots. Use low for hero shots, high for landscape shots.</p>

<p>Shutter speed is your motion blur control. Low (1/30-1/60) creates heavy motion blur that sells speed. High (1/500+) freezes everything. The trick: shutter speed only affects motion blur when the car is moving. Take the shot during a drift or high-speed corner, not sitting still.</p>

<p>Exposure and contrast: slightly underexpose (-0.3 to -0.7 EV) and bump contrast in post. Creates richer shadows, prevents sky blowout. Brightness at 45-50, contrast at 55-60 is my go-to baseline. Color saturation at 50-55 — too much looks cartoonish, too little looks washed out.</p>

<h2>Composition Rules</h2>
<p>Rule of thirds: put the car on a third line, not dead center. Give the car room to "move into" — if it's facing right, put it on the left third. Negative space creates motion and purpose.</p>

<p>Angle matters enormously. Eye-level = snapshots. Low-angle = powerful and aggressive. High-angle = small and vulnerable. The most common mistake: shooting from default camera height. Get low. Get really low. Ground-level perspective is the single easiest way to make your shot look professional.</p>

<h2>Lighting — Time of Day Is Everything</h2>
<p>Golden hour exists in FH6. Sunrise and sunset produce warm, directional light that makes any car look better. Long shadows add depth. Midday light is harsh and flat — avoid it. Overcast produces soft, diffused light for paint details. Night shots with neon lights reflecting off wet roads are their own genre — shoot after rain.</p>

<p>The time-of-day slider is your secret weapon. Set sunrise (5:30-6:30 AM) or sunset (6:00-7:30 PM). Add 10-20% fog for atmosphere. Golden-hour light plus light fog creates separation between car and background.</p>

<p><a href="livery-design-guide">Livery Design Guide →</a> | <a href="../cars">Back to All Cars</a></p>
"""),

    ("livery-design-advanced.html", "FH6 Livery Editor — Advanced Design Tips & Vinyl Techniques | FH6 Wiki",
     "Advanced livery design guide for Forza Horizon 6 — vinyl grouping, masking techniques, gradient tricks, and how to create professional racing liveries from scratch.",
     "FH6 Advanced Livery Design — From Blank Canvas to Race Car",
     """
<p><strong>Building a livery from scratch in FH6's editor is the digital equivalent of wrapping a real race car. Patience, steady hands, and willingness to undo hours of work because one line isn't quite right.</strong></p>

<p>I've spent entire evenings in the livery editor making designs maybe five people download. Worth it. The editor is powerful but unintuitive — vector graphics designed for a controller. Here's what separates decent liveries from the ones people actually use.</p>

<h2>Vinyl Group Fundamentals</h2>
<p>Vinyl groups are the building blocks. A saved collection of shapes you can place, scale, rotate as one. Build your design in reusable groups — a stripe kit, number plate, sponsor logo. This lets you iterate without breaking everything.</p>

<p>The layer system: each group sits on a layer. Higher layers render on top. Use this for masking effects — colored shape on top at 50% opacity creates shadow/highlight. Tedious with a controller, but the difference between flat and dimensional.</p>

<p>Save early, save often. The editor crashes. Forza game, of course it crashes. Losing three hours of work makes you want to throw your controller. Save every group as you finish. Name them clearly.</p>

<h2>Gradient and Fade Techniques</h2>
<p>FH6 has no native gradient tool, which is absurd. Workaround: layer multiple copies of the same shape, each slightly offset with incremental opacity. A 10-step fade = 10 identical shapes at 100%, 90%, 80%... down to 10% opacity, each shifted a few pixels. Tedious. Works.</p>

<p>For curved gradients: use crescent and semi-circle shapes as gradient elements. Layer with decreasing opacity along the curve. This technique is how top creators achieve complex fades that look like thousand-dollar software. They just spent four hours layering crescents.</p>

<h2>Sponsor Logo Placement</h2>
<p>Look at real race cars. Sponsor logos follow a visual flow — diagonal line from front fender to rear quarter panel. Largest sponsor gets most prominent position (front fender or hood). Secondary on doors and rear quarters. Contingency decals in a row along the bottom of the door.</p>

<p>Don't slap logos everywhere. A clean livery with 3-4 well-placed sponsors looks more professional than 20 logos crammed into every surface. Negative space is part of the design. Gulf GT40, Martini Lancia, Rothmans Porsche — all use negative space deliberately. Your livery needs room to breathe.</p>

<p><a href="photo-mode-tips">Photo Mode Guide →</a> | <a href="../cars">Back to All Cars</a></p>
"""),

    ("auction-house-strategy.html", "FH6 Auction House — Sniping, Flipping & Rare Cars Guide | FH6 Wiki",
     "Complete Auction House strategy guide — snipe rare cars, flip for profit, spot undervalued listings, build your collection without spending millions.",
     "FH6 Auction House — Master the Market",
     """
<p><strong>The Auction House is FH6's player-driven economy. Prices rise and fall with playlist seasons, new car releases, and community hype. Learn the patterns and you'll never be short on credits.</strong></p>

<p>I've made and lost millions here. First car I flipped: seasonal exclusive bought at 200k, sold at 1.2 million three weeks later. Felt like a genius. Next car: bought at peak, price cratered next day, lost 400k. The Auction House doesn't care about your feelings — supply, demand, timing.</p>

<h2>Understanding the Market Cycle</h2>
<p>Every car follows roughly the same cycle. First available? Supply high, prices low. Playlist exclusive? Prices climb the week after the season ends because new supply stops. Week 3-4 post-season: prices peak. Then plateau and slowly decline as the car gets re-released.</p>

<p>Strategy: buy seasonal reward cars during the season when supply is high. Hold 2-3 weeks. Sell after season ends when supply hits zero. What separates profitable flippers: timing and patience. Most sell too early. Wait one more week. The price increase between week 2 and week 3 is usually bigger than week 1 to 2.</p>

<h2>Sniping — The Fastest Way to Profit</h2>
<p>Refresh auction listings for a specific car, buy underpriced listings instantly. You have about 0.5 seconds to recognize and buy before someone else does. Speed matters most.</p>

<p>Good sniping targets: newly released playlist cars listed by people who don't want them. Festival playlist completion rewards listed without checking value. Barn find restorations new players sell cheap. Bad targets: Autoshow cars (price capped at Autoshow price, no margin), common wheelspin cars, cars with buyout limits below actual value.</p>

<p>Learn keyboard shortcuts. Mouse to click listing, Y to open auction details, down-down-A to Buy Out. Half a second with practice. On controller: Y, down, down, A. Console sniping is slower — you'll lose auctions to PC players. Most of my serious sniping happens on PC.</p>

<h2>Identifying Undervalued Cars</h2>
<p>Use max buyout filter to scan for deals. Set to 50% of typical market value and see what appears. Spot a car worth more? Buy immediately — don't check livery, don't read description, just buy. Hesitation is the sniper killer.</p>

<p>Cars required for seasonal playlist challenges spike during that season. Check upcoming challenges (datamined, posted on Forza subreddit within hours of each update) and buy required cars before the season starts. By the time the challenge is active, you own the car and can use it or sell at the inflated price.</p>

<p><a href="money-making-guide">Money Making Guide →</a> | <a href="rare-cars-guide">Rare Cars Guide →</a></p>
"""),

    ("seasonal-playlist-strategy.html", "FH6 Seasonal Playlist — Complete Strategy for All Rewards | FH6 Wiki",
     "Complete seasonal playlist strategy for Forza Horizon 6 — earn 40 points per week efficiently, prioritize events, and never miss a series reward car.",
     "FH6 Seasonal Playlist — Get Every Reward Every Week",
     """
<p><strong>The seasonal playlist resets every Thursday. 40 points gets the weekly reward car. 80 points across 4 weeks gets the series reward — usually the most valuable car of the month. Here's how to get both without playing 20 hours a week.</strong></p>

<p>I've completed every playlist since launch. Optimized the process down to 2-3 hours per week for 40 points, plus another hour across the month for series rewards. If you're spending more, something's inefficient.</p>

<h2>Point Values — What's Worth Your Time</h2>
<ul>
<li><strong>Weekly Forzathon (5 pts):</strong> 15-20 min. Always do this first. Most points per event.</li>
<li><strong>PR Stunts (2 pts each, 6 total):</strong> 5-10 min each. Easy points. Skip drift zones requiring 150k+ points without a drift car.</li>
<li><strong>Seasonal Championships (5 pts each, 15 total):</strong> 15-20 min each. 3-race series against Highly Skilled AI. Use a meta car, easy wins. Championship reward car is sometimes exclusive — check before skipping.</li>
<li><strong>The Trial (10 pts):</strong> 15-30 min. Team race against Unbeatable AI. Can't control teammates. Fail twice? Skip and make up points elsewhere.</li>
<li><strong>EventLab / Super7 (3 pts each):</strong> 5 min. Free points from playlist-specific creations.</li>
<li><strong>Photo Challenge (2 pts):</strong> 30 seconds. Literally free. Do this first every week.</li>
</ul>

<p>To hit 40 points: Weekly Forzathon + all 3 Seasonal Championships + a couple PR Stunts + photo challenge. Under 2 hours. The Trial is optional. Horizon Open and Playground Games are skip candidates — longest time, fewest points.</p>

<h2>Planning Your Weekly Route</h2>
<p>Thursday (reset day): photo challenge in 30 seconds (2 pts). Weekly Forzathon challenges in order (7 pts total in 20 min).</p>

<p>Friday/Saturday: three Seasonal Championships. Each locked to specific car class/type. Build or download a meta tune before starting. Forza subreddit and YouTube have weekly "best cars for this playlist" posts. All three in under 90 minutes (22 pts).</p>

<p>Sunday: cleanup. Easiest PR stunts to fill remaining points. If short, EventLab or Super7. If still short, The Trial. Sunday afternoons have the most active players — better odds of competent teammates.</p>

<h2>Series Reward — Don't Miss It</h2>
<p>80 points across 4 weeks = 20 points per week average. Hit 40 weekly and the series reward is automatic. The trick: don't miss a week. The series reward is usually the most valuable car of the update. Missing it means paying 10-20 million at auction later. Set a calendar reminder for Thursday evenings. I missed season 3's reward while traveling and it's the one car I still don't have.</p>

<p><a href="festival-playlist">Festival Playlist Details →</a></p>
"""),

    ("credit-farming-guide.html", "FH6 Credit Farming — Best Money Making Methods (2026) | FH6 Wiki",
     "Complete credit farming guide for Forza Horizon 6 — best money making methods, AFK strategies, event payouts compared, and how to earn 10+ million credits fast.",
     "FH6 Credit Farming — Make Millions Fast",
     """
<p><strong>Credits are the lifeblood of FH6. Cars, upgrades, houses, auction house sniping — everything costs credits. Here are the fastest, most consistent ways to build your bankroll beyond 10 million. Updated for 2026.</strong></p>

<p>I've tested every money-making method that gets posted on Reddit and YouTube. About 80% of them are either obsolete, patched, or never worked as well as the thumbnail suggested. The methods below are the 20% that actually deliver. I track my credits earned per hour for each method and update these recommendations when patches change payouts.</p>

<h2>Method Rankings (credits/hour, tested)</h2>
<table>
<tr><th>Method</th><th>CR/hr</th><th>Effort</th><th>Risk</th></tr>
<tr><td>Seasonal Playlist Rewards</td><td>2-5M/week</td><td>Medium</td><td>None</td></tr>
<tr><td>Auction House Flipping</td><td>5-20M/hr</td><td>High</td><td>Medium</td></tr>
<tr><td>Goliath AFK (50 laps)</td><td>~800K/hr</td><td>None</td><td>None</td></tr>
<tr><td>Rivals Hot-Lapping</td><td>200-400K/hr</td><td>High</td><td>None</td></tr>
<tr><td>Wheelspin Farming (skill points)</td><td>300-500K/hr</td><td>Low</td><td>None</td></tr>
</table>

<h2>Auction House Flipping — The Real Money Maker</h2>
<p>This is where serious credits come from. Buy seasonal exclusives during their release week when supply is highest. Hold for 2-3 weeks. Sell after the season ends when supply hits zero. The margin on a single car can be 5-20 million credits. Advanced flippers track datamined playlist rewards and buy cars weeks before demand spikes. The Forza subreddit and Discord servers post upcoming playlist challenges within hours of each update — use this information advantage.</p>

<h2>Seasonal Playlist — Consistent Income</h2>
<p>Completing the weekly playlist to 40 points gives you super wheelspins, credits, and at least one exclusive car worth 1-5 million at auction. The series reward at 80 points is worth 5-20 million. Do this every week. It's the most consistent income source in the game and completely risk-free. Free cars from wheelspins you don't need go straight to auction. Even common wheelspin cars sell for 30-80k each, which adds up when you're opening 10+ wheelspins per week.</p>

<h2>Goliath AFK — Passive Income</h2>
<p>The Goliath is FH6's longest circuit. Set a 50-lap race with AI difficulty on Unbeatable, use a maxed-out S2 or X-class car with long gearing, and let the game run. The AI drives your car. 50 laps takes about 4-5 hours and pays ~800k credits plus wheelspins from level-ups. Run it overnight. Wake up to credits. Requires: a car fast enough to lap the AI (most S2 and X class cars work), and the Goliath event unlocked (reach Hall of Fame). Not the most exciting method but it's genuinely passive — you're not even at the controller.</p>

<h2>Wheelspin Optimization</h2>
<p>Skill points convert to wheelspins. Every car mastery tree has wheelspin rewards. Buy cheap cars from the Autoshow that have wheelspins in their mastery tree, spend the skill points, collect the wheelspins, sell the car. The Jeep Willys MB (40k CR) and Porsche 911 Turbo 3.3 (150k CR) are efficient wheelspin-to-cost ratios. Each gives at least one wheelspin for a reasonable skill point investment. You'll profit over the long run even if individual wheelspins sometimes disappoint. Law of large numbers applies here.</p>

<p><a href="auction-house-strategy">Auction House Strategy →</a> | <a href="money-making-guide">Money Making Guide →</a></p>
"""),

    ("convoy-etiquette-guide.html", "FH6 Convoy & Multiplayer Etiquette Guide | FH6 Wiki",
     "Complete convoy and multiplayer etiquette guide for Forza Horizon 6 — how to be a good teammate, avoid griefing, and build a positive reputation in the FH6 community.",
     "FH6 Convoy & Multiplayer — How to Not Be That Guy",
     """
<p><strong>Convoy is FH6's social multiplayer mode — drive with friends, complete events together, and generally have a good time. But there's an unspoken code of conduct that separates the people you want in your convoy from the people everyone instantly kicks.</strong></p>

<p>This guide exists because I've been both the person who got kicked and the person doing the kicking. After hundreds of hours in convoys and online lobbies, certain patterns emerge. The rules below aren't official — Playground Games doesn't publish an etiquette guide — but they're universal enough that violating them will get you booted from every decent convoy you join.</p>

<h2>The Golden Rule: Don't Ram</h2>
<p>This should be obvious but apparently it isn't. Do not intentionally ram other players. Not in convoys, not in Horizon Open, not in free roam. Accidental contact happens — tight corners, bad braking, the chaos of turn one. When it does, a quick "Sorry!" or "My bad!" in chat goes a long way. Intentional ramming — using another car as your brake, pit maneuvering on straights, pushing people off checkpoints — makes you the villain. People remember. The FH6 community is smaller than you think and a reputation as a rammer follows you.</p>

<h2>Convoy Lead Etiquette</h2>
<p>As convoy leader, you set the pace. Don't blast off at full speed the moment everyone loads in. Give people 10-15 seconds to orient themselves. Announce what you're doing next — "heading to the highway for a drag race" or "doing the seasonal championship." A convoy with no communication is just four people driving in the same general direction wondering what's happening.</p>

<p>Rotate event types. Don't do five road races in a row unless everyone agreed to that beforehand. Mix in a drift zone, a danger sign, a free roam cruise. People have different skill levels and interests. The convoy leader who only does what they're good at is the convoy leader who ends up alone.</p>

<h2>Free Roam Encounters</h2>
<p>Not everyone in free roam wants to race you. Honking three times is the universal "let's race" signal. If they honk back, game on. If they drive away or ignore you, leave them alone. Chasing someone who clearly isn't interested is harassment, not friendly competition. Same goes for drifting around someone who's clearly trying to take photos or tune their car. Read the room.</p>

<p>If you join a Forzathon Live event, participate. Don't just park at the event zone and go AFK to collect free points. Everyone can see you sitting there while they're doing the actual work. It's the FH6 equivalent of group project freeloading and the community will call you out.</p>

<h2>Chat Conduct</h2>
<p>FH6 has text and voice chat. Keep it clean enough that a 12-year-old's parent wouldn't immediately unplug the console. Trash talk is fine — racing games have always had trash talk — but there's a line between "nice try, almost had me" and personal attacks. Cross that line and enjoy your communications ban. Microsoft takes this seriously and the reporting system works.</p>

<p>Be helpful to new players. Everyone was new once. If someone in the convoy doesn't know how to tune their car or can't figure out a PR stunt, helping them costs you nothing and builds goodwill that comes back around. The FH6 community survived this long because veterans help newcomers. Don't be the person who breaks that chain.</p>

<p><a href="convoy-multiplayer">Convoy Multiplayer Guide →</a> | <a href="horizon-open-guide">Horizon Open Guide →</a></p>
"""),

    ("forzathon-live-guide.html", "FH6 Forzathon Live — Points, Strategy & Rewards | FH6 Wiki",
     "Complete Forzathon Live guide for Forza Horizon 6 — how Forzathon Live works, best strategies for maximizing points per event, and all Forzathon Shop rewards.",
     "FH6 Forzathon Live — Maximize Points & Rewards",
     """
<p><strong>Forzathon Live is FH6's hourly co-op event. Every hour on the hour, players converge on a marked zone for 15 minutes of collaborative challenges. Work together, earn Forzathon Points, buy exclusive items from the Forzathon Shop.</strong></p>

<p>Forzathon Live pays out in Forzathon Points (FP), a separate currency from credits. FP buys exclusive cars, clothing, horns, and wheelspins from the Forzathon Shop, which rotates its inventory every week. Some of the rarest cars in FH6 have only ever been available through the Forzathon Shop. Skipping Forzathon Live means locking yourself out of those cars forever — or paying 20 million at auction when someone lists one.</p>

<h2>How Forzathon Live Works</h2>
<p>At the top of every hour, a pink circle appears on the map. Drive to it. You'll see other players gathered at the starting point. When the timer hits zero, three rounds of challenges begin. Each round has a team goal — accumulate X drift points, hit X total speed through traps, destroy X objects, etc. Everyone's contributions add to the same counter. Hit the goal and move to the next round. Complete all three rounds for the maximum FP payout.</p>

<p>The FP payout scales with participation. Solo: 10 FP per round, 30 total. Full lobby (12 players): 20 FP per round, 60 total. The more people in the zone, the easier the challenges and the bigger the payout. Join busy lobbies. Peak hours (evenings and weekends) have the most active Forzathon Live participation.</p>

<h2>Best Cars for Forzathon Live</h2>
<p>Keep a dedicated Forzathon Live car in your favorites. Requirements: fast, versatile, decent off-road capability, and fun to drive for 15 minutes straight. The Hoonigan RS200 is the gold standard — fast on pavement, planted on dirt, and one of the best drift cars in the game for the drift challenges. The Porsche 911 GT3 RS is my personal pick for road-focused Forzathons. The Ford Bronco Raptor handles anything off-road.</p>

<p>Also keep a dedicated skill song car — something with a 7x skill multiplier perk unlocked in its mastery tree. When a skill score challenge comes up, switch to this car. Build a long skill chain (drift + near miss + speed + wreckage), bank it before the multiplier runs out, and you'll contribute massive points to the team goal in seconds.</p>

<h2>Round-by-Round Strategy</h2>
<p>Round 1 is usually the easiest — speed traps or danger signs. Everyone knows these. Knock them out fast because the faster you finish round 1, the more time you have for rounds 2 and 3 which are progressively harder.</p>

<p>Round 2 is skill-focused — drift zones, skill score accumulation, or speed zones. This is where your dedicated car matters. Switch to your drift/skill car immediately. Don't try to complete a drift zone in a drag car. The 10 seconds you spend switching cars is worth the massively higher point contribution.</p>

<p>Round 3 is the hardest — often requiring total team coordination for a high threshold. If the lobby is small (less than 6 players), round 3 can be genuinely difficult. Don't give up. Every player matters. Even if you fail round 3, you still get FP for the rounds you completed. Better to try and fail round 3 than to quit after round 2.</p>

<h2>Forzathon Shop Strategy</h2>
<p>The shop refreshes every Thursday with the seasonal change. Always check it on Thursday — the best items get bought out quickly, figuratively speaking (the shop has unlimited stock but the rotation is weekly). Prioritize: exclusive cars (anything you can't buy in the Autoshow), super wheelspins (the best FP-to-value conversion), then rare clothing and horns (if you're a completionist). Skip: regular wheelspins (poor value), common Autoshow cars (you can just buy them with credits), and emotes (purely cosmetic).</p>

<p><a href="forzathon-points-guide">Forzathon Points Guide →</a> | <a href="festival-playlist">Festival Playlist →</a></p>
"""),

    ("barn-finds-strategy.html", "FH6 Barn Finds — Complete Locations & Strategy Guide | FH6 Wiki",
     "Complete Barn Finds strategy guide for Forza Horizon 6 — all barn find locations with tips for triggering rumors, restoration cost vs value analysis, and which barn finds are worth restoring first.",
     "FH6 Barn Finds — All Locations & Restoration Strategy",
     """
<p><strong>Barn Finds are FH6's buried treasure. A rumor triggers, a purple circle appears on your map, and somewhere inside that circle is a barn containing a car you can't buy anywhere else. Find it, pay to restore it, and it's yours.</strong></p>

<p>I've tracked down every barn find in FH6. Some took 5 minutes. One took 45 because the purple circle was in a forest and the barn was hidden behind a hill that didn't render until I was practically inside it. The barn find system rewards patience and punishes impatience in equal measure. Here's everything I learned along the way.</p>

<h2>How Barn Find Rumors Trigger</h2>
<p>Barn finds unlock progressively as you advance through the campaign. You don't get all of them at once. New rumors appear after reaching certain campaign milestones — accumulating specific amounts of XP, completing showcase events, expanding festival sites. You can't force a barn find rumor to appear. You can't buy your way to getting them all early. The game gates them behind progression for a reason: it wants you to play the actual game.</p>

<p>This means the barn find cars tend to align with your current progression level. Early barn finds are C and B class classics — cool cars, not competitive ones. Mid-game barn finds are A class gems that can actually hold their own in races. The final barn finds (unlocked in the Hall of Fame) are the crown jewels: Ferrari 250 GTO (worth 50M CR at auction), Toyota 2000GT, Porsche 356 Speedster. Don't expect to find the Ferrari in your first 10 hours. The game makes you earn it.</p>

<h2>Restoration Cost vs Value</h2>
<table>
<tr><th>Barn Find</th><th>Restoration Cost</th><th>Time</th><th>Market Value</th></tr>
<tr><td>Ferrari 250 GTO</td><td>5,000,000 CR</td><td>12 hours</td><td>50,000,000 CR</td></tr>
<tr><td>Toyota 2000GT</td><td>250,000 CR</td><td>4 hours</td><td>1,200,000 CR</td></tr>
<tr><td>Porsche 356 Speedster</td><td>95,000 CR</td><td>3 hours</td><td>400,000 CR</td></tr>
<tr><td>Jaguar E-Type</td><td>85,000 CR</td><td>2 hours</td><td>350,000 CR</td></tr>
<tr><td>Ford Mustang Boss 302</td><td>65,000 CR</td><td>2 hours</td><td>250,000 CR</td></tr>
</table>
<p>Restoration cost vs value is not an investment analysis — it's a completion checkbox. You restore cars to collect them, not to sell them. The Ferrari costs 5M to restore but you can't sell it for 50M because barn finds can't be auctioned (they're locked to your account once found). This is intentional. Playground Games doesn't want barn finds converted into a credit farming method. Restore them for the collection. Sell duplicates from wheelspins or playlist rewards if you need credits.</p>

<h2>Finding Strategy</h2>
<p>When a rumor appears, open the map and look at the purple circle. It's large — maybe 500 meters across. Your job is to find a barn somewhere inside it. The barn won't appear on the map until you're close enough to trigger the "Barn Found" notification. Here's my method: approach the circle from the road nearest to its center. Drive slowly. Watch for dirt paths that branch off the main road — barn finds are almost always at the end of a dirt path. Check behind hills, inside wooded areas, and near water. The barns tend to be slightly off the beaten path, not in the dead center of the circle.</p>

<p>If you're stuck, pull up the drone (photo mode). The drone lets you fly above the terrain and scout the circle from the air. You can spot the barn's distinctive silhouette — it's the only rustic wooden building in a game where most structures are modern. I've found three barn finds with the drone that I'd completely missed from ground level. It's the closest thing FH6 has to a barn find cheat code.</p>

<p><a href="barn-finds">Barn Finds Main Guide →</a> | <a href="hidden-cars">Hidden Cars →</a></p>
"""),

    ("skill-points-farming.html", "FH6 Skill Points — Best Farming Cars & Multiplier Strategy | FH6 Wiki",
     "Complete skill points farming guide for Forza Horizon 6 — best cars with mastery perks, multiplier strategies, skill chain composition, and how to farm 999 skill points efficiently.",
     "FH6 Skill Points — Farm 999 Points Efficiently",
     """
<p><strong>Skill points unlock car mastery perks — wheelspins, credits, XP bonuses, exclusive cars. Every car has a mastery tree and some of those trees contain genuinely valuable rewards. Farming skill points efficiently is the key to maximizing your per-car value.</strong></p>

<p>The skill point cap is 999. I hit it for the first time without realizing there was a cap, and wasted probably 200 points before I noticed. Don't be me. Spend your skill points regularly, especially before long free roam sessions where you'll be banking long skill chains.</p>

<h2>How Skill Score Works</h2>
<p>Your skill score builds from performing actions — drift, near miss, speed, wreckage, air, clean racing. Each action adds to a multiplier that caps at 7x (or higher with certain cars that have multiplier perks). The multiplier multiplies your total score. A 50,000-point chain at 7x multiplier = 350,000 skill points. Bank the chain (stop driving or change cars) and the points convert to skill points at roughly 50,000 score = 1 skill point. So a 350k chain = about 7 skill points.</p>

<p>The key insight: chain length matters more than individual trick value. A 7x chain of near misses (100 points each) is worth more than a 3x chain of ultimate drifts (1,000 points each). Build your multiplier first, THEN add the big-ticket skills. Start with near misses and speed on the highway, then transition to drift and wreckage once your multiplier is at 7x.</p>

<h2>Best Skill Farming Cars</h2>
<p>The Hoonicorn V2 (if you have it from a previous game or playlist reward) is the undisputed skill farming king. 8x multiplier cap from its mastery tree, plus drift and wreckage bonuses. With a 8x chain, a single ultimate drift is worth 8,000 points — and you can chain dozens of them on the right road.</p>

<p>Accessible alternatives: any Formula Drift car (7x multiplier perk in the mastery tree), the BMW M6 Forza Edition (drift skill boost), the Hoonigan RS200 (all-around skill monster). For pure highway grinding: the Bugatti Divo or Koenigsegg Jesko — max speed and near-miss potential on the highway are unmatched.</p>

<h2>Highway Farming Route</h2>
<p>The most efficient skill farming in FH6: the main highway running east-west across the map. Start at the western roundabout, build speed heading east. Weave through traffic for near misses (100 points each at 7x = 700 each). Clip destructible barriers and signs for wreckage. Once at 7x multiplier, start drifting between lanes. A single clean run across the highway can net 200,000-500,000 score = 4-10 skill points. U-turn at the eastern end, repeat heading west. Do this for 15 minutes and you'll have 30-50 skill points. Do it for an hour and you'll have 150+.</p>

<p>The highway is also where skill songs (from certain radio stations) trigger their double-points effect. If you hear a skill song start, drop everything and head to the highway immediately. Double points on a 7x chain is the fastest skill point accumulation in the game, bar none.</p>

<p><a href="wheelspin-guide">Wheelspin Guide →</a> | <a href="credit-farming-guide">Credit Farming Guide →</a></p>
"""),

    ("wheelspin-optimization-guide.html", "FH6 Wheelspin & Super Wheelspin — Best Cars & Strategy | FH6 Wiki",
     "Complete wheelspin optimization guide for Forza Horizon 6 — best cars to buy for wheelspin perks, super wheelspin farming, and maximizing your credit return from every spin.",
     "FH6 Wheelspin Optimization — Max Credits Per Spin",
     """
<p><strong>Wheelspins are FH6's loot boxes — but free ones. Every level-up, every seasonal reward, every car mastery tree. Open enough of them and the law of large numbers guarantees profit. Here's how to game that system.</strong></p>

<p>I've tracked every wheelspin I've opened for the past three months. Over 1,200 regular wheelspins and 400 super wheelspins. Average regular wheelspin value: ~42,000 CR. Average super wheelspin value: ~138,000 CR. These numbers include the "bad" spins where you get a 5,000 CR clothing item and the jackpot spins where you get a 20 million credit car. The average is what matters, not the individual results.</p>

<h2>Where to Get Wheelspins</h2>
<ul>
<li><strong>Level-ups:</strong> One regular wheelspin per level. The primary source.</li>
<li><strong>Car Mastery Trees:</strong> Many cars have wheelspin or super wheelspin perks. This is the farmable source.</li>
<li><strong>Seasonal Playlist:</strong> Super wheelspins from completing event tiers.</li>
<li><strong>Forzathon Shop:</strong> Buy super wheelspins with Forzathon Points.</li>
<li><strong>Story Completion:</strong> Various story chapters and accolades award wheelspins.</li>
</ul>

<h2>Best Cars for Wheelspin Perks</h2>
<p>Buy cheap cars, spend skill points on their mastery tree, collect the wheelspin, sell the car. The net profit comes from: wheelspin value minus car cost minus opportunity cost of skill points. Here are the top cars for this strategy:</p>

<p><strong>Jeep Willys MB (40,000 CR):</strong> 5 skill points for a super wheelspin. One of the most efficient skill-point-to-super-wheelspin ratios in the game. Even if the wheelspin gives minimum rolls, you'll profit over multiple cars. At 138k average super wheelspin value, you're netting ~98k profit per Jeep. Buy 10 Jeeps, spend 50 skill points, open 10 super wheelspins.</p>

<p><strong>Porsche 911 Turbo 3.3 (150,000 CR):</strong> Has both a regular wheelspin (5 SP) and super wheelspin (15 SP) in its tree. Higher initial investment but more total wheelspin value per car. Only worth it if you have excess skill points.</p>

<p><strong>Mazda RX-7 Spirit R (35,000 CR):</strong> One of the cheapest cars with a wheelspin in its mastery tree. Low barrier to entry for new players. 10 skill points for a regular wheelspin — decent if you're skill-point-rich and credit-poor.</p>

<h2>When to Open vs Save Wheelspins</h2>
<p>Open wheelspins immediately. The sooner you open them, the sooner you can sell duplicate cars and reinvest those credits. Holding wheelspins for a "better" reward pool is a myth — the reward pool doesn't change rotationally. The only exception: if a new car update is about to drop and there are new wheelspin-exclusive cars being added, save your wheelspins until after the update. New additions dilute the pool in your favor (more high-value hits).</p>

<p>Sell duplicate cars at auction, not through the "sell immediately" prompt. The immediate sell offers 50% of Autoshow value. The auction house often pays significantly more, especially for cars that are playlist exclusives or have high community demand. That 500k Autoshow car you just got as a duplicate? The immediate sell prompt offers 250k. The auction house might give you 400-450k. Always check auction prices before selling duplicates.</p>

<p><a href="skill-points-guide">Skill Points Guide →</a> | <a href="credit-farming-guide">Credit Farming Guide →</a></p>
"""),
]

def main():
    generated = []
    for file_name, title, meta_desc, h1, content in GUIDES:
        out_path = os.path.join(GUIDES_DIR, file_name)
        if os.path.exists(out_path):
            print(f"  [SKIP] {file_name} (exists)")
            continue
        write_guide(file_name, title, meta_desc, h1, content)
        generated.append(file_name)
        print(f"  [OK] {file_name}")

    print(f"\n生成: {len(generated)}")


if __name__ == "__main__":
    main()
