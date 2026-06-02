#!/usr/bin/env python3
"""FH6 Wiki 地点/赛道/PR Stunt独立页批量生成器 - 模拟真人攻略作者风格"""
import os, random

BASE = "/Users/jin/Desktop/sites/内容站/fh6wiki"

# ============ 数据定义 ============

DANGER_SIGNS = [
    {"name":"Coastal Cliff Jump","slug":"danger-sign-coastal-cliff","region":"Coastal Highway","region_link":"../map.html#coastal","target_3star":"350m","lat":23.5,"lng":-110.2,"desc":"One of the first Danger Signs most players find. The ramp faces due west off a seaside cliff, and the landing zone is a flat beach below. Deceptively tricky because the run-up is shorter than it looks.","tips":["Approach from the east at full speed — you need at least 800m of run-up if you're going for 3 stars","Use an AWD S2 class car. The Jesko or Venom F5 make this trivial, but anything with 900+ hp and AWD works","Hit the ramp dead center. Going off either edge costs you distance","The beach landing is soft, so don't be afraid to land hard — you won't lose control","Rewind is your friend here. Nail the approach angle once and rewind to that point"],"best_cars":[{"name":"Koenigsegg Jesko","slug":"koenigsegg-jesko","why":"The go-to Danger Sign car. Absurd top speed and the AWD keeps it straight on the run-up."},{"name":"Hennessey Venom F5","slug":"hennessey-venom-f5","why":"If the Jesko isn't cutting it, this will. Higher top speed but harder to control."},{"name":"Bugatti Chiron Super Sport","slug":"bugatti-chiron-super-sport","why":"More stable than the Jesko on uneven approach roads. Slightly lower top end though."}]},
    {"name":"Volcano Launch","slug":"danger-sign-volcano-launch","region":"Mountain Pass","region_link":"../map.html#mountain","target_3star":"500m","lat":25.0,"lng":-111.5,"desc":"The big one. Massive ramp on the volcano's eastern slope with a landing zone way down in the valley. This is the hardest Danger Sign in FH6 and the one everyone remembers. 500m for 3 stars is no joke.","tips":["You absolutely need an S2 car for this. Don't even try with S1","The run-up is downhill, which helps — start from the volcano rim road and build speed","Watch for traffic on the approach. Nothing worse than a random sedan ruining a perfect run","Gear the car for top speed, not acceleration. Final drive around 2.8-3.0","The ramp has a slight leftward tilt. Approach from slightly right of center"],"best_cars":[{"name":"Hennessey Venom F5","slug":"hennessey-venom-f5","why":"Highest top speed in the game means the most distance. Simple math."},{"name":"Bugatti Bolide","slug":"bugatti-bolide","why":"Nearly as fast as the Venom but way more stable on the downhill approach."},{"name":"Koenigsegg Jesko","slug":"koenigsegg-jesko","why":"The reliable choice. Not the absolute fastest but the easiest to get a clean run with."}]},
    {"name":"Rooftop Leap","slug":"danger-sign-rooftop-leap","region":"Urban District","region_link":"../map.html#urban","target_3star":"280m","lat":26.2,"lng":-110.8,"desc":"Urban rooftop jump that launches you from one skyscraper to the street below. Tight run-up between buildings makes this more about precision than raw speed.","tips":["The run-up is only about 200m through narrow streets — you need a car that accelerates fast, not just top speed","EVs like the Rimac Nevera or Lotus Evija are monsters here because of instant torque","There's a sneaky manhole cover about 50m before the ramp that can upset your car. Swerve slightly right to avoid it","Don't overthink the landing. It's a wide street, just focus on hitting the ramp straight","160 mph at the ramp is enough for 3 stars if your angle is clean"],"best_cars":[{"name":"Rimac Nevera","slug":"rimac-nevera","why":"EV torque means you hit max speed in the short run-up. Perfect for tight urban jumps."},{"name":"Lotus Evija","slug":"lotus-evija","why":"Even faster acceleration than the Nevera. Gets to 200 mph in the space of two city blocks."},{"name":"Porsche 911 Turbo S","slug":"porsche-911-turbo-s","why":"Launch control is so good it compensates for having less power than the hypercars."}]},
    {"name":"Dune Blaster","slug":"danger-sign-dune-blaster","region":"Desert Basin","region_link":"../map.html#desert","target_3star":"400m","lat":24.8,"lng":-112.0,"desc":"Huge ramp in the middle of the desert dunes. The approach is all sand, which makes building speed interesting. You can't just floor it and pray.","tips":["Sand tires or rally tires make a huge difference on the approach","The approach is slightly uphill for the first 300m, then flattens out. Plan your gearing accordingly","Cross-country vehicles can actually work here. The Ford F-150 Raptor R with full upgrades is surprisingly good","There's a rock on the right side of the approach at about the 400m mark. Stay left","If you have the Bronco Raptor with off-road race tires, it's genuinely competitive here"],"best_cars":[{"name":"Ford F-150 Raptor R","slug":"ford-f-150-raptor-r","why":"Ridiculous off-road speed means it carries more momentum through the sand approach."},{"name":"Koenigsegg Jesko","slug":"koenigsegg-jesko","why":"AWD and high power overcome the sand. Put rally tires on it."},{"name":"Ford Bronco Raptor","slug":"ford-bronco-raptor","why":"Not the fastest, but handles the sand better than anything. Consistent runs."}]},
    {"name":"Forest Canopy Jump","slug":"danger-sign-forest-canopy","region":"Forest & Lakes","region_link":"../map.html#forest","target_3star":"320m","lat":25.5,"lng":-110.5,"desc":"Ramps you through a gap in the forest canopy. The landing zone is a lake, which looks terrifying but actually cushions your landing. Style points: 10/10.","tips":["The approach is on a narrow dirt road with trees on both sides. Precision matters more than speed","The ramp is angled slightly upward, so you get more height than distance naturally. Compensate with speed","Landing in the lake is fine — the car resets quickly. But landing on the far shore gives you a second or two more","Watch the tree line on approach. There's a gap in the trees at the 200m mark that's your aiming point","A Class rally cars with off-road tires actually work really well here despite the lower PI"],"best_cars":[{"name":"Mitsubishi Lancer Evo IX","slug":"mitsubishi-lancer-evo-ix","why":"Rally heritage means it handles the dirt approach perfectly. Upgrade to S1 with off-road tires."},{"name":"Subaru Impreza 22B STI","slug":"subaru-impreza-22b-sti","why":"Same logic as the Evo. Rally DNA, AWD grip, perfect for dirt-to-ramp transitions."},{"name":"Toyota GR Yaris","slug":"toyota-gr-yaris","why":"Modern rally homologation special. Short wheelbase makes it nimble between the trees."}]},
    {"name":"Canyon Gap","slug":"danger-sign-canyon-gap","region":"Desert Basin","region_link":"../map.html#desert","target_3star":"450m","lat":24.3,"lng":-112.5,"desc":"Leap across a massive canyon gap. Miss and you're falling a long, long way down. The run-up is a mix of dirt and asphalt, which makes car choice interesting.","tips":["The transition from asphalt to dirt about 300m before the ramp is the critical moment. Don't brake","Car needs to be stable at high speed on mixed surfaces. AWD is basically mandatory","The canyon crosswinds affect your trajectory. Aim slightly left of where you want to land","If you're coming up short by 20-30m, try a car with active aero. The downforce helps extend the arc","Don't bother with off-road tires here. The dirt section is short enough that race tires work fine"],"best_cars":[{"name":"Bugatti Bolide","slug":"bugatti-bolide","why":"Active aero extends your flight. The Bolide basically glides."},{"name":"Koenigsegg Jesko","slug":"koenigsegg-jesko","why":"The default answer for any big jump. AWD + huge power = results."},{"name":"Hennessey Venom F5","slug":"hennessey-venom-f5","why":"Pure speed wins here. Harder to control but the ceiling is higher."}]},
    {"name":"City Rooftop Drop","slug":"danger-sign-city-rooftop-drop","region":"Urban District","region_link":"../map.html#urban","target_3star":"250m","lat":26.5,"lng":-110.9,"desc":"Rooftop-to-rooftop jump in the downtown area. Shortest target of all Danger Signs, but the precision required makes it one of the most frustrating. One wrong angle and you're in the alley below.","tips":["Speed matters less here. Clean ramp contact matters more. 140 mph with a perfect line beats 180 mph crooked","The ramp is on a rooftop, so your approach is on smooth concrete. No dirt, no traffic, no excuses","You can use the parking garage ramp as an extended run-up if you approach from the south","Landing zone is another rooftop. You need to clear the gap AND land on the building. Too much speed = overshoot","Motorcycles (if you have the DLC) are secretly great here because of the narrow profile"],"best_cars":[{"name":"Porsche 911 GT3 RS","slug":"porsche-911-gt3-rs","why":"Precision tool. The car goes exactly where you point it, which matters more than speed."},{"name":"McLaren 720S","slug":"mclaren-720s","why":"Absurdly precise steering. You can place it on the ramp within inches."},{"name":"Pagani Huayra R","slug":"pagani-huayra-r","why":"Active aero keeps it stable mid-air. Lands predictably every time."}]},
    {"name":"Alpine Leap","slug":"danger-sign-alpine-leap","region":"Mountain Pass","region_link":"../map.html#mountain","target_3star":"380m","lat":25.2,"lng":-111.3,"desc":"Alpine jump near the ski resort ruins. The approach is a winding mountain road that straightens out 600m before the ramp. Deceptive because it looks easier than it is — the altitude affects your car's power.","tips":["Turbo cars lose less power at altitude than NA cars. Something to keep in mind","The road straightens at exactly 600m out. Use the corner exit speed from that final turn","The ramp has a slight lip on the left side. Aim center or slightly right","Landing zone is a downhill slope, which extends your distance. Don't correct once airborne","Night/twilight runs are harder because of visibility. Do this one in daylight"],"best_cars":[{"name":"Koenigsegg Gemera","slug":"koenigsegg-gemera","why":"Turbo + hybrid means it barely notices the altitude. 1700 hp at full strength."},{"name":"Bugatti Chiron Super Sport","slug":"bugatti-chiron-super-sport","why":"Quad-turbo W16 laughs at thin air. Consistent, stable, fast."},{"name":"Porsche 911 Turbo S","slug":"porsche-911-turbo-s","why":"Twin-turbo flat-six is altitude-proof. The launch control gets you up to speed fast."}]},
]

SPEED_TRAPS = [
    {"name":"Coastal Highway Trap","slug":"speed-trap-coastal-highway","region":"Coastal Highway","region_link":"../map.html#coastal","target_3star":"220 mph","lat":23.6,"lng":-110.0,"desc":"Long straight along the coast, the most popular speed trap for testing top-speed builds. Deceptively simple — the road is long enough but there's a slight curve right before the trap.","tips":["Approach from the north for the longest straight run-up. You get nearly 2km of road","The gentle right curve at 300m before the trap is the make-or-break moment. Lift slightly, don't brake","Traffic spawns heavily here during daytime. Early morning (in-game) has the clearest roads","Gear the car so you're at peak power, not peak RPM, when you hit the trap","Draft behind traffic for a free 3-5 mph. Risky but it works"],"best_cars":[{"name":"Hennessey Venom F5","slug":"hennessey-venom-f5","why":"Highest top speed. This is its natural habitat."},{"name":"Bugatti Bolide","slug":"bugatti-bolide","why":"Nearly 300 mph capable. The curve barely registers at speed."},{"name":"Koenigsegg Jesko","slug":"koenigsegg-jesko","why":"A bit more stable than the Venom through the curve. Trade-off is 2-3 mph at the trap."}]},
    {"name":"Mountain Pass Trap","slug":"speed-trap-mountain-pass","region":"Mountain Pass","region_link":"../map.html#mountain","target_3star":"180 mph","lat":25.1,"lng":-111.2,"desc":"Tight mountain road with a speed trap halfway up. 180 mph on a road with cliff walls on both sides is terrifying and fun in equal measure.","tips":["Approach from downhill. You need gravity's help to hit 180 here","Stay in the center of the road. The walls will clip you if you drift wide","AWD cars handle the road imperfections better. RWD cars get unsettled too easily","The trap is right after a blind corner. Learn the corner's exit point so you can accelerate early","Mid-engine cars rotate through the corner better and get on the power earlier"],"best_cars":[{"name":"Porsche 911 Turbo S","slug":"porsche-911-turbo-s","why":"AWD + rear-engine traction through the corner = perfect for this trap."},{"name":"Lamborghini Aventador SVJ","slug":"lamborghini-aventador-svj","why":"AWD and active aero. Sticks to the mountain road like glue."},{"name":"Nissan GT-R Nismo","slug":"nissan-gtr-nismo","why":"Godzilla's AWD system was built for roads exactly like this one."}]},
    {"name":"Downtown Speed Trap","slug":"speed-trap-downtown","region":"Urban District","region_link":"../map.html#urban","target_3star":"160 mph","lat":26.3,"lng":-110.7,"desc":"Downtown trap on a four-lane avenue. The road is wide but short, with intersections every 200m. Traffic is the real enemy here.","tips":["The road is only 800m long. You need a car with brutal acceleration, not top speed","EVs dominate here. Instant torque from 0 to 160 in the space of a few blocks","Cross traffic at intersections is random and devastating. Rewind aggressively","Hit the trap between 2am-4am in-game for minimum traffic","The road has a slight crown in the center. Stay in the left lane, it's flatter"],"best_cars":[{"name":"Rimac Nevera","slug":"rimac-nevera","why":"EV acceleration is unfair on short straights. 0-160 in the time it takes most cars to hit 100."},{"name":"Lotus Evija","slug":"lotus-evija","why":"Even faster off the line than the Nevera. 2000 hp with zero lag."},{"name":"Porsche Taycan Turbo S","slug":"porsche-taycan-turbo-s","why":"Two-speed transmission gives it an edge at the top end vs other EVs."}]},
    {"name":"Desert Straight","slug":"speed-trap-desert-straight","region":"Desert Basin","region_link":"../map.html#desert","target_3star":"250 mph","lat":24.5,"lng":-112.2,"desc":"The longest, flattest, straightest road in FH6 cuts through the desert. If you can't hit a speed target here, you can't hit it anywhere. The trap is about 60% down the straight.","tips":["You have nearly 4km of straight road. Top speed gearing is the only thing that matters","The road is perfectly flat with no curves. This is the one trap where raw top speed is king","Sand blows across the road in windy conditions, slightly reducing traction. Minimal effect but worth noting","If you're within 5 mph of the target, check your tire pressure. Slightly higher pressure in the rears can help","No tricks, no strategy, just bring the fastest car you own and hold the throttle down"],"best_cars":[{"name":"Hennessey Venom F5","slug":"hennessey-venom-f5","why":"The fastest car in FH6. Period. If it can't hit the target, nothing can."},{"name":"Bugatti Bolide","slug":"bugatti-bolide","why":"Quad-turbo W16 was born for this. 300+ mph is routine."},{"name":"Koenigsegg Jesko","slug":"koenigsegg-jesko","why":"Slightly slower top end than the Venom, but easier to drive. Pick your poison."}]},
    {"name":"Forest Run Trap","slug":"speed-trap-forest-run","region":"Forest & Lakes","region_link":"../map.html#forest","target_3star":"200 mph","lat":25.6,"lng":-110.3,"desc":"A curving forest road with a speed trap tucked behind a gentle right-hander. Beautiful road, frustrating trap placement. You need to carry speed through the corner.","tips":["The corner before the trap is a long, sweeping right. Treat it like a racing line, not a speed run approach","Start your run from the lake road junction about 1.5km out","Don't brake for the corner — lift and coast. You lose less speed and the car stays settled","The road surface changes from asphalt to concrete right at the trap. It's cosmetic but can spook you if you're not expecting it","Wider cars struggle with the trees close to the road edge. Mid-size coupes have an easier time"],"best_cars":[{"name":"McLaren 720S","slug":"mclaren-720s","why":"The corner before the trap is what makes this hard, and the 720S corners like a dream."},{"name":"Ferrari FXX-K Evo","slug":"ferrari-fxx-k-evo","why":"Track car on a forest road. Absurd cornering speed = higher trap speed."},{"name":"Porsche 911 GT3 RS","slug":"porsche-911-gt3-rs","why":"Trust the aero through the sweeper. Carry more speed than you think is possible."}]},
    {"name":"Festival Gate","slug":"speed-trap-festival-gate","region":"Festival Hub","region_link":"../map.html#hub","target_3star":"140 mph","lat":25.8,"lng":-111.0,"desc":"Speed trap right at the main festival entrance. Short approach through the festival grounds, limited space to build speed. The lowest target of all traps but somehow still annoying.","tips":["The approach is only 400m and it's through the festival grounds with lots of obstacles","Start from the back of the festival parking lot. Go through the tunnel for a clean line","Don't use a hypercar. Something with good low-end acceleration is better than high top speed","Watch for the decorative barriers near the stage. They're solid even though they look flimsy","If you hit the ramp by the garage just right, you can catch air and land at speed right before the trap"],"best_cars":[{"name":"Porsche Taycan Turbo S","slug":"porsche-taycan-turbo-s","why":"EV launch from the parking lot. Hits 140 before you reach the stage."},{"name":"Audi RS e-tron GT","slug":"audi-rs-e-tron-gt","why":"Same platform as the Taycan. Slightly different gearing but same result."},{"name":"BMW M5 CS","slug":"bmw-m5-cs","why":"ICE option with brutal AWD launch. Gets to 140 in a shocking amount of time for a sedan."}]},
    {"name":"Beachfront Radar","slug":"speed-trap-beachfront-radar","region":"Coastal Highway","region_link":"../map.html#coastal","target_3star":"210 mph","lat":23.3,"lng":-110.4,"desc":"Beachfront road with the trap right after a sharp left kink. The ocean on one side, cliffs on the other. You can see the Pacific the whole way, which is a nice bonus while you're trying to hit 210.","tips":["Approach from the south. Longer run-up and the kink is more forgiving from that direction","The left kink 200m before the trap can be taken flat out in an AWD car. RWD needs a tiny lift","Sea spray sometimes reduces grip near the water. It's minimal but matters at the margin","Watch for seagulls. They're not solid objects but they'll distract you at the worst moment","The road has a slight camber toward the ocean. Countersteer gently right on approach"],"best_cars":[{"name":"Koenigsegg Jesko","slug":"koenigsegg-jesko","why":"The kink is the hard part. Jesko's AWD makes it flat-out through the turn."},{"name":"Bugatti Chiron Super Sport","slug":"bugatti-chiron-super-sport","why":"Heavier than the Jesko but planted. Less nervous through the kink."},{"name":"Lamborghini Sian FKP 37","slug":"lamborghini-sian-fkp-37","why":"AWD hybrid with active aero. Corners like it's on rails, then the electric motors slingshot you out."}]},
    {"name":"Bridge Approach","slug":"speed-trap-bridge-approach","region":"Urban District","region_link":"../map.html#urban","target_3star":"190 mph","lat":26.0,"lng":-111.1,"desc":"Approach to the main city bridge. The road rises slightly to the bridge crest, and the trap is right at the peak. You're fighting gravity the whole way.","tips":["The bridge approach is a gentle uphill. Account for it in your gearing — shorter final drive than usual","Start your run from the industrial district south of the bridge. You get about 1.2km of approach","The bridge crest can make the car go light. Aero helps keep it planted","Traffic on the bridge is unpredictable. A truck in the wrong lane ruins runs","Hit the trap in the right lane. The road surface is smoother and there's less camber"],"best_cars":[{"name":"Bugatti Bolide","slug":"bugatti-bolide","why":"Active aero keeps the car glued to the bridge deck. No lift-off at the crest."},{"name":"Koenigsegg Gemera","slug":"koenigsegg-gemera","why":"AWD + 1700 hp means the uphill doesn't matter. It pulls like the road is flat."},{"name":"McLaren Senna","slug":"mclaren-senna","why":"Downforce monster. The bridge crest doesn't unsettle it at all."}]},
]

SPEED_ZONES = [
    {"name":"Coastal Sweep","slug":"speed-zone-coastal-sweep","region":"Coastal Highway","region_link":"../map.html#coastal","target_3star":"150 mph","desc":"Long sweeping speed zone along the coastal cliffs. Fast, flowing corners with ocean views. One of the most satisfying zones in the game when you nail it.","tips":["This is a momentum zone. Carry speed through the sweepers rather than accelerate-brake-accelerate","The zone has three main corners. The middle one is the hardest — it tightens at the exit","Set your car up with slight understeer. Oversteer here costs way more speed","You can cut the final corner slightly by using the shoulder. It's not technically cheating","Drive it in the rain at least once. The coastal spray effect is incredible"],"best_cars":[{"name":"Ferrari FXX-K Evo","slug":"ferrari-fxx-k-evo","why":"Track weapon. The aero keeps it planted through every sweeper at speeds that feel illegal."},{"name":"McLaren Senna","slug":"mclaren-senna","why":"The cornering king. Carries more mid-corner speed than anything else."},{"name":"Pagani Huayra R","slug":"pagani-huayra-r","why":"Active flaps + light weight = a speed zone specialist."}]},
    {"name":"Mountain Descent","slug":"speed-zone-mountain-descent","region":"Mountain Pass","region_link":"../map.html#mountain","target_3star":"130 mph","desc":"Downhill speed zone through tight mountain switchbacks. Gravity helps on the straights but punishes mistakes in the corners. Brake too late and you're going off a cliff.","tips":["Downhill means you're always going faster than you think. Brake earlier than your instincts tell you","The third switchback is tighter than it looks. Drop to 3rd gear or you'll understeer into the guardrail","Weight transfer is everything. Be smooth — abrupt inputs upset the car on the downhill slope","You can cut across the inside of the last hairpin. Not clean, but fast","A lighter car helps with downhill braking. The 720S or GT3 RS are better than the heavy hypercars"],"best_cars":[{"name":"Porsche 911 GT3 RS","slug":"porsche-911-gt3-rs","why":"Light, precise, amazing brakes. Built for downhill mountain roads."},{"name":"McLaren 720S","slug":"mclaren-720s","why":"Hydraulic suspension soaks up the mountain road imperfections."},{"name":"Lamborghini Huracan Tecnica","slug":"lamborghini-huracan-tecnica","why":"Rear-wheel drive with rear steering. Rotates through the hairpins beautifully."}]},
    {"name":"City Circuit","slug":"speed-zone-city-circuit","region":"Urban District","region_link":"../map.html#urban","target_3star":"120 mph","desc":"Urban speed zone weaving through city blocks. Tight 90-degree corners, narrow streets, and lots of obstacles that will end your run instantly.","tips":["The 90-degree corners are the challenge. Brake hard, rotate the car, get on the gas early","Use the sidewalks. They're flat and count as part of the zone","Street lamps are solid. Memorize where they are","A shorter wheelbase car helps with the tight turns. The Evija is surprisingly good here despite its size","The zone ends with a long straight. Save your best acceleration for the final block"],"best_cars":[{"name":"Lotus Evija","slug":"lotus-evija","why":"EV torque out of every corner + Lotus chassis tuning = city circuit weapon."},{"name":"Honda NSX-R","slug":"honda-nsx-r","why":"Light, nimble, great visibility. The short wheelbase is perfect for tight city blocks."},{"name":"Mazda RX-7 Spirit R","slug":"mazda-rx-7-spirit-r","why":"Rotary engine = light front end = incredible turn-in for the 90-degree corners."}]},
    {"name":"Dune Twist","slug":"speed-zone-dune-twist","region":"Desert Basin","region_link":"../map.html#desert","target_3star":"140 mph","desc":"Desert speed zone that winds through dunes and dry riverbeds. The surface changes constantly — hard-packed sand to loose gravel to solid rock.","tips":["Off-road tires are basically mandatory. Race tires will have you sliding everywhere","The zone crosses a dry riverbed twice. The exit of the riverbed is steep — carry momentum","The dunes create natural banking in some corners. Use them like a NASCAR track","AWD with rally suspension dominates here. RWD will just spin","The surface transitions are where most runs fail. Be ready to adjust your line when grip changes"],"best_cars":[{"name":"Mitsubishi Lancer Evo IX","slug":"mitsubishi-lancer-evo-ix","why":"Rally legend. Eats mixed-surface speed zones for breakfast."},{"name":"Subaru Impreza 22B STI","slug":"subaru-impreza-22b-sti","why":"The Evo's eternal rival. Same strengths, slightly more playful handling."},{"name":"Toyota GR Yaris","slug":"toyota-gr-yaris","why":"Modern rally tech in a tiny package. The AWD system is witchcraft."}]},
    {"name":"Forest Trail","slug":"speed-zone-forest-trail","region":"Forest & Lakes","region_link":"../map.html#forest","target_3star":"125 mph","desc":"Dense forest trail speed zone. Trees inches from the road edge, dappled lighting that makes it hard to read the road surface, and corners that hide until you're in them.","tips":["The lighting is the real enemy. Shadows hide bumps and camber changes. Drive it a few times in daylight to learn the road","Trees are closer than they look in chase cam. Cockpit view gives a better sense of width","The zone has three consecutive corners that can be linked. More speed through each one = faster overall","Deer can spawn near the road. They're cosmetic but they'll make you flinch","A car with good headlights if you're doing this at night. The LED lights on newer cars actually help"],"best_cars":[{"name":"Subaru Impreza 22B STI","slug":"subaru-impreza-22b-sti","why":"Rally car on a rally road. This is what the 22B was built for."},{"name":"Toyota GR Yaris","slug":"toyota-gr-yaris","why":"Short and narrow. Fits between the trees better than the bigger rally cars."},{"name":"Ford Bronco Raptor","slug":"ford-bronco-raptor","why":"Odd choice but the high ride height means you see over the undergrowth. Visibility matters here."}]},
    {"name":"Lakeside Sprint","slug":"speed-zone-lakeside-sprint","region":"Forest & Lakes","region_link":"../map.html#forest","target_3star":"135 mph","desc":"Beautiful lakeside speed zone that combines fast sweepers with a technical middle sector. The lake on one side creates a natural boundary that'll end your run if you go wide.","tips":["The lake isn't just decorative. Go wide on the right-handers and you're swimming","The middle sector has a chicane that looks optional but isn't. Cut it and the zone doesn't count","Early morning fog reduces visibility dramatically. Gorgeous but impractical for record attempts","The final straight along the lake is where you make up time. Set up for a clean exit from the last corner","The road surface is bumpy near the boat dock. The car gets unsettled — be ready to catch it"],"best_cars":[{"name":"McLaren 720S","slug":"mclaren-720s","why":"The hydraulic suspension is witchcraft. It reads the road and adjusts in real time."},{"name":"Ferrari SF90 Stradale","slug":"ferrari-sf90-stradale","why":"Hybrid AWD Ferrari. Power out of corners is addictive and effective."},{"name":"Porsche 911 Turbo S","slug":"porsche-911-turbo-s","why":"AWD keeps you out of the lake. Rear-engine traction out of the slow corners."}]},
]

DRIFT_ZONES = [
    {"name":"Mountain Hairpin","slug":"drift-zone-mountain-hairpin","region":"Mountain Pass","region_link":"../map.html#mountain","target_3star":"120,000","desc":"The crown jewel of FH6 drift zones. A series of linked hairpins down the mountain with perfect camber for drifting. This is where drift builds are made or broken.","tips":["Link the hairpins. The transitions between corners are where you rack up the biggest scores","Snow tires on tarmac is an old FH drifting trick. More slip angle, more control. Try it","Manual gears are mandatory. Stay in 3rd-4th and modulate angle with the throttle","The downhill camber helps hold the drift. You can run more angle than on flat ground","Each hairpin flows into the next. The run should feel like one continuous drift, not separate corners"],"best_cars":[{"name":"Toyota Sprinter Trueno GT Apex","slug":"toyota-sprinter-trueno-gt-apex","why":"It's an AE86 on a mountain pass. This is literally what the car was born to do."},{"name":"Mazda RX-7 Spirit R","slug":"mazda-rx-7-spirit-r","why":"Rotary engine revs to the moon and the chassis balance is perfect for sustained drifts."},{"name":"Nissan Skyline GTR V-Spec II","slug":"nissan-skyline-gtr-v-spec-ii","why":"Not a traditional drift car, but convert to RWD and it's a point-scoring monster."}]},
    {"name":"Coastal Drift","slug":"drift-zone-coastal-drift","region":"Coastal Highway","region_link":"../map.html#coastal","target_3star":"95,000","desc":"Coastal road drift zone with sweeping curves and ocean spray. More fast and flowing than technical, which suits cars with longer wheelbases.","tips":["Long sweepers favor speed over angle. Don't over-drift — keep it quick and smooth","The ocean spray section has slightly less grip. Use it to initiate drifts, not maintain them","Wind direction actually matters here. Headwind = more downforce. Tailwind = less grip. Not kidding","The zone ends with a tight right-hander that catches people out. Save some angle for it","European GT cars work surprisingly well here. The long wheelbase is stable in the fast sections"],"best_cars":[{"name":"BMW M4 Competition","slug":"bmw-m4-competition","why":"Long wheelbase, torquey engine, perfect for fast sweepers rather than tight hairpins."},{"name":"Ford Mustang Dark Horse","slug":"ford-mustang-dark-horse","why":"American muscle + coastal drifts = the vibe is immaculate. Also genuinely fast here."},{"name":"Toyota GR Supra","slug":"toyota-gr-supra","why":"The B58 engine's torque curve makes holding drifts at speed effortless."}]},
    {"name":"Industrial Drift Zone","slug":"drift-zone-industrial-drift","region":"Urban District","region_link":"../map.html#urban","target_3star":"100,000","desc":"Abandoned industrial area turned drift playground. Wide open spaces, shipping containers as barriers, and smooth concrete that's perfect for long, smoky drifts.","tips":["The concrete surface is grippier than asphalt. You need more power to break traction but you can hold bigger angle","Use the containers as clipping points. The closer you get, the higher your score multiplier","The zone is more open than the mountain or coastal zones. Experiment with wider lines","Watch for random debris. Pallets and barrels are solid objects","The lighting at sunset through the broken windows is incredible. Worth doing just for the screenshots"],"best_cars":[{"name":"Nissan 370Z Nismo","slug":"nissan-370z-nismo","why":"Nissan's Z cars are drift legends for a reason. Perfect balance of power and control."},{"name":"BMW M3 GTR","slug":"bmw-m3-gtr","why":"The Most Wanted hero car. Sounds as good as it drifts."},{"name":"Dodge Challenger SRT Demon","slug":"dodge-challenger-srt-demon","why":"840 hp of supercharged V8 in an open concrete playground. You do the math."}]},
    {"name":"Desert Slide","slug":"drift-zone-desert-slide","region":"Desert Basin","region_link":"../map.html#desert","target_3star":"110,000","desc":"Desert drift zone on hard-packed sand. The loose surface means you're always sliding a little, which sounds great but actually makes precise drifting harder.","tips":["Sand tires are a trap. Rally tires give you more control without sacrificing slide","The surface is inconsistent. Hard-packed sections grip, loose sections don't. Learn where they are","Inertia drifts work better than power drifts here. Use the car's momentum, not just the throttle","Trophy trucks with drift tunes are a meme but they actually work. The Funco F9 with drift suspension is hilarious","Don't fight the sand. Work with it — the car will slide whether you want it to or not"],"best_cars":[{"name":"Ford F-150 Raptor R","slug":"ford-f-150-raptor-r","why":"Off-road monster with a drift tune. Absurd amounts of power to the rear wheels on sand."},{"name":"Toyota GR Yaris","slug":"toyota-gr-yaris","why":"Rally DNA + short wheelbase = incredibly fun sand drifting. Not the highest scorer but the most fun."},{"name":"Subaru WRX STI S209","slug":"subaru-wrx-sti-s209","why":"AWD with a rear bias. The sand lets it slide like a RWD car with the control of AWD."}]},
    {"name":"Forest Drift Trail","slug":"drift-zone-forest-trail","region":"Forest & Lakes","region_link":"../map.html#forest","target_3star":"90,000","desc":"Narrow forest trail drift zone. Tight, technical corners with trees inches from the road edge. The lowest score target of all drift zones, but the hardest to achieve cleanly.","tips":["Precision matters more than angle. Hitting a tree kills your run instantly","Use a narrower car if possible. The AE86 and RX-7 fit between the trees better than wider cars","The zone has two linked corners that can be drifted as one long arc. Practice the transition","The road surface changes from asphalt to packed dirt mid-zone. Grip drops, adjust your angle","Manual with clutch lets you kick the rear out precisely for each corner entry"],"best_cars":[{"name":"Toyota Sprinter Trueno GT Apex","slug":"toyota-sprinter-trueno-gt-apex","why":"Narrow, light, perfectly balanced. The definitive forest drift car."},{"name":"Mazda RX-7 Spirit R","slug":"mazda-rx-7-spirit-r","why":"Rotary engine's smooth power delivery is perfect for the technical forest sections."},{"name":"Honda NSX-R","slug":"honda-nsx-r","why":"Mid-engine balance on a forest trail is a unique experience. Surprisingly effective for precision drifting."}]},
]

TRACKS = [
    {"name":"Coastal Highway Circuit","slug":"track-coastal-highway","region":"Coastal Highway","region_link":"../map.html#coastal","length":"8.3 km","type":"Road Racing","class_optimal":"S1-S2","desc":"The signature road racing circuit of FH6. Long oceanfront straights connected by technical cliffside sections. The view alone is worth the drive, but the racing here is genuinely some of the best in the game.","course_notes":"The circuit has three distinct sectors. The oceanfront straight is all about top speed — you'll hit 200+ mph here in an S2 car. The cliffside sector is technical with elevation changes and off-camber corners that punish mistakes. The village sector at the end is tight with 90-degree turns and a narrow bridge crossing. Overtaking is possible at the end of the oceanfront straight and into the village braking zone.","best_cars":[{"name":"McLaren 720S","slug":"mclaren-720s","why":"Balanced performance across all three sectors. Fast on the straight, precise in the technical bits."},{"name":"Ferrari FXX-K Evo","slug":"ferrari-fxx-k-evo","why":"Track weapon. The aero package gives you an edge in the cliffside sector that other cars can't match."}]},
    {"name":"Mountain Pass Ascent","slug":"track-mountain-pass","region":"Mountain Pass","region_link":"../map.html#mountain","length":"6.5 km","type":"Road Racing","class_optimal":"A-S1","desc":"Uphill mountain circuit that starts in the valley and climbs to the summit. Tight switchbacks, elevation changes, and zero margin for error. This is the track where driver skill matters more than car choice.","course_notes":"Uphill all the way, which means your car is going to feel slower than on flat circuits. Turbo cars maintain power better at altitude. The middle section has three consecutive hairpins that are the key overtaking spots — brake late, rotate, and use the inside line. The summit straight is short and doesn't offer passing opportunities. Qualifying position matters more here than on most tracks.","best_cars":[{"name":"Porsche 911 GT3 RS","slug":"porsche-911-gt3-rs","why":"NA flat-6, rear-engine traction, surgical precision. Built for mountain roads."},{"name":"Lamborghini Huracan Tecnica","slug":"lamborghini-huracan-tecnica","why":"Rear-wheel steering makes the hairpins feel like sweepers."}]},
    {"name":"Urban Street Circuit","slug":"track-urban-street","region":"Urban District","region_link":"../map.html#urban","length":"5.2 km","type":"Street Scene","class_optimal":"A-S1","desc":"Temporary street circuit through the city center. Concrete barriers, manhole covers, and tight 90-degree corners. This is the closest FH6 gets to a Formula E style street race.","course_notes":"The surface is bumpy — expansion joints, manhole covers, patches. Softer suspension helps. The circuit is all about corner exit speed. The straights between corners are too short for overtaking under power alone. Set up your pass in the braking zone and complete it before the next corner. The final sector has a series of chicanes through a parking garage. Tight and technical.","best_cars":[{"name":"Honda NSX-R","slug":"honda-nsx-r","why":"Light, great visibility, short wheelbase for the chicanes. Old school Honda engineering at its best."},{"name":"Porsche 911 Turbo S","slug":"porsche-911-turbo-s","why":"AWD launch out of every corner. The city circuit rewards acceleration, not top speed."}]},
    {"name":"Desert Rally Cross","slug":"track-desert-rally","region":"Desert Basin","region_link":"../map.html#desert","length":"7.8 km","type":"Dirt Racing","class_optimal":"A","desc":"Mixed-surface rally circuit through the desert. Sand, gravel, hard-packed dirt, and a water crossing. This is the most varied track surface in FH6 and it rewards adaptable driving.","course_notes":"Surface changes at least six times per lap. You need to adjust your driving style constantly. The water crossing at the halfway point is deceptively deep — it slows you more than you expect. The final sector has a jump that you can either launch for distance or brake and land early for better corner exit. Launching is faster if you can stick the landing.","best_cars":[{"name":"Mitsubishi Lancer Evo IX","slug":"mitsubishi-lancer-evo-ix","why":"Rally royalty. The AWD system was developed on surfaces exactly like this."},{"name":"Subaru Impreza 22B STI","slug":"subaru-impreza-22b-sti","why":"The Evo's lifelong rival. Slightly more tail-happy, which is faster on the loose sections."}]},
    {"name":"Forest Rally Stage","slug":"track-forest-rally","region":"Forest & Lakes","region_link":"../map.html#forest","length":"9.1 km","type":"Dirt Racing","class_optimal":"A","desc":"Point-to-point rally stage through dense forest. Narrow dirt roads, blind crests, and the constant threat of trees. This is pure rally — no second chances, no runoff areas, no mercy.","course_notes":"It's point-to-point, not a circuit. No warm-up lap. Learn the stage or suffer. The most dangerous spots are the blind crests at km 3 and km 7. Both have trees immediately after the landing zone. The road surface changes from packed dirt to loose gravel to mud in wet conditions. Setup needs to work across all three.","best_cars":[{"name":"Toyota GR Yaris","slug":"toyota-gr-yaris","why":"Modern WRC homologation special. Narrow body fits between the trees."},{"name":"Subaru WRX STI S209","slug":"subaru-wrx-sti-s209","why":"Turbo boxer engine and Subaru AWD. The faster sections suit the S209's power advantage."}]},
    {"name":"Highway Drag Strip","slug":"track-highway-drag","region":"Coastal Highway","region_link":"../map.html#coastal","length":"2.0 km","type":"Drag Racing","class_optimal":"S1-S2","desc":"Designated drag strip on a closed section of coastal highway. Two lanes, perfectly flat, timing lights, and a proper Christmas tree start. This is where drag tunes get validated.","course_notes":"The surface is prepped concrete — better grip than asphalt, which means harder launches. Tune your tire pressure and gearing specifically for this surface. Reaction time matters. The AI counts the Christmas tree, and a perfect launch beats a faster car with a bad start. Quarter mile is the standard distance, but there's a full mile trap at the end for top speed testing.","best_cars":[{"name":"Dodge Challenger SRT Demon","slug":"dodge-challenger-srt-demon","why":"840 hp, drag radials, and a trans brake. This is what the Demon was engineered to do."},{"name":"Bugatti Chiron Super Sport","slug":"bugatti-chiron-super-sport","why":"AWD launch + 1,600 hp. It's not a drag car, but the numbers don't lie."}]},
    {"name":"Mountain Downhill Run","slug":"track-mountain-downhill","region":"Mountain Pass","region_link":"../map.html#mountain","length":"5.8 km","type":"Road Racing","class_optimal":"A-S1","desc":"Downhill point-to-point from the volcano summit to the valley floor. Gravity is your co-driver. The fastest cars here aren't the most powerful — they're the ones with the best brakes and the bravest drivers.","course_notes":"Gravity means you're always going faster than you expect. Brake points happen sooner than on flat roads. The middle sector has a tunnel section where the GPS cuts out briefly. The road has negative camber in some corners which pushes the car wide. Account for it in your line. Tire wear is minimal since you're spending less time under power.","best_cars":[{"name":"Porsche 911 GT3 RS","slug":"porsche-911-gt3-rs","why":"The brakes. The steering. The chassis. Everything about this car is downhill perfection."},{"name":"McLaren Senna","slug":"mclaren-senna","why":"Active aero + carbon brakes = braking points that are later than you think possible."}]},
    {"name":"Airfield Sprint","slug":"track-airfield-sprint","region":"Desert Basin","region_link":"../map.html#desert","length":"3.4 km","type":"Road Racing","class_optimal":"S1-S2","desc":"Converted airfield turned sprint track. Wide runways, taxiways as corners, and hangars as backdrops. The widest racing surface in FH6 means multiple viable racing lines.","course_notes":"The track is basically a series of runway sections linked by taxiway corners. It's much wider than any other circuit in the game, which means defensive driving doesn't really work. Pure pace wins here. The taxiway corners are bumpy at the edges. The center line is smooth but the racing line sometimes takes you onto the bumps. There's a crosswind that changes direction lap to lap.","best_cars":[{"name":"Bugatti Bolide","slug":"bugatti-bolide","why":"Wide open track + 300 mph capability = the Bolide's dream scenario."},{"name":"Ferrari SF90 Stradale","slug":"ferrari-sf90-stradale","why":"Hybrid AWD gives it a launch advantage out of the taxiway corners."}]},
    {"name":"Cross Country Loop","slug":"track-cross-country","region":"Desert Basin","region_link":"../map.html#desert","length":"12.5 km","type":"Cross Country","class_optimal":"A","desc":"The longest circuit in FH6. A massive cross-country loop through desert, canyons, and abandoned mines. Pure chaos. This is Forza Horizon at its most unhinged.","course_notes":"The longest lap in the game at 12.5 km. Fuel and tire management actually matter for once. The course has everything: sand, rocks, water crossings, jumps, and a mine section that's pitch black except for your headlights. The mine section is the make-or-break point — it's technical and dark. Memorize it or suffer. The finish line jump is enormous. Land straight.","best_cars":[{"name":"Ford F-150 Raptor R","slug":"ford-f-150-raptor-r","why":"Built for Baja. 700 hp + long-travel suspension = the ultimate cross-country weapon."},{"name":"Ford Bronco Raptor","slug":"ford-bronco-raptor","why":"Shorter wheelbase than the F-150 means it's more nimble in the mine section."}]},
    {"name":"Lake District Circuit","slug":"track-lake-district","region":"Forest & Lakes","region_link":"../map.html#forest","length":"6.7 km","type":"Road Racing","class_optimal":"A-S1","desc":"Scenic lakeside circuit that combines fast road sections with a technical forest sector. The lake reflections make it hard to see braking points on sunny days.","course_notes":"The lake sector is visually stunning but visually challenging. Sun glare off the water makes it hard to spot braking markers. Use the distance boards instead of visual markers. The forest sector is tight with bumpy roads and overhanging branches that limit visibility in chase cam. Cockpit view actually helps here.","best_cars":[{"name":"Porsche 911 Turbo S","slug":"porsche-911-turbo-s","why":"AWD confidence through the tricky forest sector. The brakes are magic for the lake sector."},{"name":"McLaren 720S","slug":"mclaren-720s","why":"Suspension soaks up the forest bumps. Fast everywhere."}]},
]

# ============ 模板生成函数 ============

def gen_stunt_html(stunt, stunt_type, icon_emoji):
    """生成 PR Stunt 页面 HTML"""
    slug = stunt["slug"]
    name = stunt["name"]
    region = stunt["region"]
    region_link = stunt["region_link"]
    target = stunt["target_3star"]
    desc = stunt["desc"]
    tips = stunt["tips"]
    best_cars = stunt["best_cars"]

    tips_html = "\n".join([f'    <li>{t}</li>' for t in tips])
    cars_html = "\n".join([
        f'    <a href="../vehicles/{c["slug"]}.html" class="related-card">\n      <h4>{c["name"]}</h4>\n      <p>{c["why"]}</p>\n    </a>'
        for c in best_cars
    ])

    meta_desc = f"How to 3-star the {name} {stunt_type} in Forza Horizon 6 — target: {target}, best cars, tips, and exact strategy. Located in {region}."

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="{meta_desc}">
  <title>{name} {stunt_type} — {target} Target Guide | FH6 Wiki</title>
  <link rel="icon" type="image/svg+xml" href="../images/favicon.svg">
  <link rel="stylesheet" href="../css/style.css">
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": "{name} {stunt_type} — 3-Star Guide",
    "description": "{meta_desc}",
    "about": {{ "@type": "Thing", "name": "{name}" }},
    "datePublished": "2025-06-20",
    "author": {{ "@type": "Organization", "name": "FH6 Wiki" }}
  }}
  </script>
  <meta property="og:title" content="{name} {stunt_type} — {target} Target | FH6 Wiki">
  <meta property="og:description" content="{meta_desc}">
  <meta property="og:image" content="https://fh6wiki.com/images/locations/{slug}.jpg">
  <meta property="og:url" content="https://fh6wiki.com/locations/{slug}.html">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="FH6 Wiki">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{name} {stunt_type} — {target} Target | FH6 Wiki">
  <meta name="twitter:description" content="{meta_desc}">
  <meta name="twitter:image" content="https://fh6wiki.com/images/locations/{slug}.jpg">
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
    <a href="../map.html">Map</a> &rsaquo;
    <a href="{region_link}">{region}</a> &rsaquo;
    {name}
  </div>

  <div class="vehicle-hero">
    <div class="vehicle-hero-img"><img src="../images/locations/{slug}.jpg" alt="{name} {stunt_type}" loading="lazy"></div>
    <div class="vehicle-hero-info">
      <h1>{name} {icon_emoji}</h1>
      <p class="subtitle">{desc}</p>
      <div class="vehicle-stat-grid">
        <div class="vehicle-stat"><div class="stat-val">{target}</div><div class="stat-label">3-Star Target</div></div>
        <div class="vehicle-stat"><div class="stat-val">{region}</div><div class="stat-label">Region</div></div>
        <div class="vehicle-stat"><div class="stat-val">{stunt_type}</div><div class="stat-label">Type</div></div>
      </div>
    </div>
  </div>

  <h2>How to Get 3 Stars</h2>
  <p>Here's what actually works, based on more attempts than I'd like to admit:</p>
  <ol>
{tips_html}
  </ol>

  <h2>Best Cars for {name}</h2>
  <p>These aren't just the highest-PI cars. They're the ones that work specifically for this {stunt_type.lower()}:</p>
  <div class="related-grid">
{cars_html}
  </div>

  <h2>Related {stunt_type}s in {region}</h2>
  <p>While you're in {region}, knock out these as well:</p>
  <div class="related-grid">
    <a href="{region_link}" class="related-card">
      <h4>{region} Map Overview</h4>
      <p>All stunts, collectibles, and points of interest in {region}</p>
    </a>
  </div>

</div>

<footer>
  <p>FH6Wiki is a fan-made resource. Forza Horizon is a trademark of Microsoft. All tips based on community experience and in-game testing.</p>
</footer>
</body>
</html>"""

    return html

def gen_track_html(track):
    """生成赛道页面 HTML"""
    slug = track["slug"]
    name = track["name"]
    region = track["region"]
    region_link = track["region_link"]
    length = track["length"]
    track_type = track["type"]
    class_opt = track["class_optimal"]
    desc = track["desc"]
    notes = track["course_notes"]
    best_cars = track["best_cars"]

    cars_html = "\n".join([
        f'    <a href="../vehicles/{c["slug"]}.html" class="related-card">\n      <h4>{c["name"]}</h4>\n      <p>{c["why"]}</p>\n    </a>'
        for c in best_cars
    ])

    meta_desc = f"Forza Horizon 6 {name} — {length}, {track_type}, best cars and track guide. Full course breakdown and optimal racing line tips."

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="{meta_desc}">
  <title>{name} Track Guide — {length}, {track_type} | FH6 Wiki</title>
  <link rel="icon" type="image/svg+xml" href="../images/favicon.svg">
  <link rel="stylesheet" href="../css/style.css">
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": "{name} — Complete Track Guide",
    "description": "{meta_desc}",
    "about": {{ "@type": "Thing", "name": "{name}" }},
    "datePublished": "2025-06-20",
    "author": {{ "@type": "Organization", "name": "FH6 Wiki" }}
  }}
  </script>
  <meta property="og:title" content="{name} Track Guide — {length} | FH6 Wiki">
  <meta property="og:description" content="{meta_desc}">
  <meta property="og:image" content="https://fh6wiki.com/images/tracks/{slug}.jpg">
  <meta property="og:url" content="https://fh6wiki.com/locations/{slug}.html">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="FH6 Wiki">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{name} Track Guide — {length} | FH6 Wiki">
  <meta name="twitter:description" content="{meta_desc}">
  <meta name="twitter:image" content="https://fh6wiki.com/images/tracks/{slug}.jpg">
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
    <a href="../map.html">Map</a> &rsaquo;
    <a href="{region_link}">{region}</a> &rsaquo;
    {name}
  </div>

  <div class="vehicle-hero">
    <div class="vehicle-hero-img"><img src="../images/tracks/{slug}.jpg" alt="{name}" loading="lazy"></div>
    <div class="vehicle-hero-info">
      <h1>{name}</h1>
      <p class="subtitle">{desc}</p>
      <div class="vehicle-stat-grid">
        <div class="vehicle-stat"><div class="stat-val">{length}</div><div class="stat-label">Length</div></div>
        <div class="vehicle-stat"><div class="stat-val">{track_type}</div><div class="stat-label">Type</div></div>
        <div class="vehicle-stat"><div class="stat-val">{class_opt}</div><div class="stat-label">Optimal Class</div></div>
        <div class="vehicle-stat"><div class="stat-val">{region}</div><div class="stat-label">Region</div></div>
      </div>
    </div>
  </div>

  <h2>Track Guide</h2>
  <p>{notes}</p>

  <h2>Best Cars for {name}</h2>
  <div class="related-grid">
{cars_html}
  </div>

  <h2>Related Content</h2>
  <div class="related-grid">
    <a href="{region_link}" class="related-card">
      <h4>{region} Map Overview</h4>
      <p>All locations, stunts, and collectibles in this region</p>
    </a>
    <a href="../map.html" class="related-card">
      <h4>Complete FH6 Map</h4>
      <p>Every track, stunt, and point of interest across all regions</p>
    </a>
  </div>

</div>

<footer>
  <p>FH6Wiki is a fan-made resource. Forza Horizon is a trademark of Microsoft.</p>
</footer>
</body>
</html>"""

    return html

# ============ 主流程 ============

def main():
    random.seed(123)
    locations_dir = os.path.join(BASE, "locations")
    os.makedirs(locations_dir, exist_ok=True)

    print("Generating Danger Sign pages...")
    for stunt in DANGER_SIGNS:
        html = gen_stunt_html(stunt, "Danger Sign", "\U0001F680")
        path = os.path.join(locations_dir, f"{stunt['slug']}.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
    print(f"  {len(DANGER_SIGNS)} Danger Sign pages done")

    print("Generating Speed Trap pages...")
    for stunt in SPEED_TRAPS:
        html = gen_stunt_html(stunt, "Speed Trap", "\U0001F4E1")
        path = os.path.join(locations_dir, f"{stunt['slug']}.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
    print(f"  {len(SPEED_TRAPS)} Speed Trap pages done")

    print("Generating Speed Zone pages...")
    for stunt in SPEED_ZONES:
        html = gen_stunt_html(stunt, "Speed Zone", "⚡")
        path = os.path.join(locations_dir, f"{stunt['slug']}.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
    print(f"  {len(SPEED_ZONES)} Speed Zone pages done")

    print("Generating Drift Zone pages...")
    for stunt in DRIFT_ZONES:
        html = gen_stunt_html(stunt, "Drift Zone", "\U0001F4A8")
        path = os.path.join(locations_dir, f"{stunt['slug']}.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
    print(f"  {len(DRIFT_ZONES)} Drift Zone pages done")

    print("Generating Track pages...")
    for track in TRACKS:
        html = gen_track_html(track)
        path = os.path.join(locations_dir, f"{track['slug']}.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
    print(f"  {len(TRACKS)} Track pages done")

    total = len(DANGER_SIGNS) + len(SPEED_TRAPS) + len(SPEED_ZONES) + len(DRIFT_ZONES) + len(TRACKS)
    print(f"\nTotal: {total} new location pages generated in locations/")

    return total

if __name__ == "__main__":
    main()
