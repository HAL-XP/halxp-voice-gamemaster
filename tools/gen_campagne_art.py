"""Pictures for the beginning of the campaign "Les Trois Vagues": the painted region and the places of chapter 1.
What already exists is kept. Usage: python tools/gen_campagne_art.py [name ...]"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import gen_art

ART = Path(__file__).resolve().parent.parent / "web" / "art"
MAP = ("Flat 2D top-down battle map for a tabletop RPG virtual tabletop, strict orthographic bird's-eye view looking straight down at 90 degrees, no perspective, "
       "no horizon, no visible cliff faces or vertical walls, like a Dungeondraft battlemap. ")
END = " Hand-painted digital illustration, muted teal and slate palette, high detail, no text, no grid lines, no characters, no border"

PICTURES = {
    "monde_cote_des_brumes": (
        "Hand-painted fantasy regional map seen straight from above, like an illustrated atlas plate without any writing. A rugged ocean coastline running from the top of the "
        "image to the bottom: the sea fills the left third, dark teal water with pale surf, reefs, a scatter of small rocky islands and a few wrecks on the rocks. The land fills "
        "the right two thirds: granite cliffs along the shore, windswept moorland with heather, a wide river estuary with a sheltered harbour in the upper part, a small round "
        "cove in the middle of the coast, a long pale rocky headland reaching into the sea in the lower left, a dark pine forest in the lower right, rolling green farmland and "
        "low hills in the upper right, a grey slate quarry scar in the middle right, thin winding dirt roads linking everything. Drifting mist over the sea, soft overcast light, "
        "muted teal, slate grey and moss green palette, fine brushwork, high detail, no text, no letters, no labels, no icons, no compass rose, no legend, no border, no frame"),
    "map_route_cotiere": MAP + (
        "A muddy coastal road four metres wide winding across the image from left to right over open moorland of heather and gorse. A low dry-stone wall runs along part of the "
        "road, a broken-down wooden handcart lies beside it, one tall standing stone, a few wind-bent thorn trees and grey boulders, a small roadside shrine of stacked stones. "
        "Along the top edge of the image the ragged cliff edge seen from above, with dark teal sea and white surf beyond it. Overcast daylight, drifting mist." + END),
    "map_baie_sacree": MAP + (
        "A small fishing cove at dusk. The lower third is dark teal sea water lapping a curved pebble beach. On the pebbles: three small wooden fishing boats pulled up, fishing "
        "nets drying on wooden racks, stacked lobster pots and barrels, a fire pit ringed with stones, and a short wooden jetty reaching into the water on the right. Along the top "
        "of the image, four small stone cottages with slate roofs seen from above, warm lantern light at their doors, a path of trodden earth between them and the beach." + END),
    "map_ruines_temple": MAP + (
        "The ruins of an ancient open-air temple on a grassy headland at night. Cracked moss-covered flagstones, a ring of broken standing stones and fallen stone columns, a large "
        "flat rectangular stone altar in the centre carved with three wavy lines, a bonfire burning on the ground beside the altar casting warm orange light, low broken walls on "
        "the top and left sides, piles of rubble, a worn stone stair entering from the bottom edge. Along the right edge of the image the ragged cliff edge seen from above with "
        "dark sea and surf beyond. Cold moonlight, mist." + END),
    "map_crique_promontoire": MAP + (
        "A sea cave hollowed under a headland, seen from above, at night. In the upper left corner a narrow stone stair cut in the rock enters the image and goes down "
        "along the left edge to a flat floor of wet dark rock and coarse sand that fills the left half and the middle of the image. The right third is a dark tidal pool "
        "of deep teal sea water, open to the sea through a low rock arch on the right edge with white foam. In the middle of the pool a small round rock island, and on it "
        "a faint pulsing blue glow coming from under the water. Rough black rock walls all around the edges, seaweed, puddles, barnacles, a few scattered pebbles. "
        "The floor is bare and empty: no furniture, no crates, no objects. Cold blue light reflected on the wet rock." + END),
    # ---- chapter 2, "Le Silence de l'Abbaye": inland, the beech forest and its abbey ----
    "monde_bois_muet": (
        "Hand-painted fantasy regional map seen straight from above, like an illustrated atlas plate without any writing. An inland country with no sea anywhere: a vast old "
        "beech and oak forest in autumn colours fills most of the image, dark green and rust canopy seen from above. A slow river winds from the top right to the bottom left, "
        "with a shallow ford and a small stone bridge. In the centre, a large clearing with a grey stone abbey: a church with a square tower, a cloister, walled gardens and "
        "fish ponds. In the upper left a smaller clearing with a few charcoal-burner huts and thin smoke. In the lower right the forest thins into pale reed marshes and still "
        "water. In the upper right bare rocky hills with a lone standing stone. On the left edge heathland where a road leaves toward the coast. Thin winding dirt roads and "
        "forest tracks link everything. Low mist between the trees, soft overcast light, muted teal, slate grey, moss green and rust palette, fine brushwork, high detail, "
        "no text, no letters, no labels, no icons, no compass rose, no legend, no border, no frame"),
    "map_gue_du_bois": MAP + (
        "A shallow river ford in an old beech forest in autumn, overcast afternoon. A river six metres wide crosses the image from top to bottom in the middle, shallow clear "
        "water over pebbles with a line of flat stepping stones and a gravel ford. A dirt forest road comes from the left edge, crosses the ford and leaves by the right edge. "
        "On the left bank a laden pack mule's fallen wicker panniers and scattered bundles on the road, a large fallen tree trunk across part of the road. On the right bank a "
        "big old oak with wide roots, mossy boulders, ferns and brambles, a small wooden wayside cross. Thick tree canopy only along the top and bottom edges, the middle open." + END),
    "map_abbaye_cloitre": MAP + (
        "A medieval stone abbey seen from above with the roofs removed, at dusk. In the centre a square cloister garth of grass with a stone well in its middle, surrounded "
        "by a covered arcade walk with columns. Along the top a long church nave with rows of wooden pews, a stone altar at its right end and a square bell tower base at its "
        "left end. On the left side a scriptorium room with rows of writing desks, candles and bookshelves. On the right side a refectory with two long tables and a kitchen "
        "hearth. Along the bottom a guest hospice with six beds, and a gatehouse with a heavy wooden gate in the bottom wall. Flagstone floors, thick grey stone walls, warm "
        "candle light in the rooms, cold blue dusk in the cloister." + END),
    "map_crypte_cloche": MAP + (
        "A large round underground crypt seen from above, lit by a few candles. Thick rough stone wall all around a circular chamber. In the exact centre a round pool of black "
        "still water in a low stone rim, and hanging just above it a huge ancient bronze bell green with verdigris and crusted with barnacles, seen from above as a big round "
        "bronze dome, with a thick rope leading from it to an iron ring in the floor. Eight stone pillars in a ring around the pool. Six stone sarcophagi against the walls. "
        "Four stone gargoyle statues crouching on low plinths between the pillars. A stone stair coming down from the bottom edge through an iron-bound door. Wet flagstones, "
        "puddles, melted candle stubs, cold teal light from the water." + END),
    "aventure_trois-vagues-2-le-silence-de-l-abbaye": (
        "Wide cinematic establishing illustration for a dark fantasy tabletop adventure cover, hand-painted digital painting, muted teal and slate palette with one warm "
        "candle-orange accent, moody atmospheric, high detail, no text, no title, no letters, no border, no people. A grey stone abbey with a square bell tower standing in a "
        "clearing of a huge misty autumn beech forest at dusk, seen from the forest road, a single warm candle-lit window, the bell tower dark and its belfry empty, crows "
        "wheeling above, wet fallen leaves on the road in the foreground"),
    # ---- chapter 3, "La Foire aux Sels": the grey marshes, a market town on stilts, a well nobody names ----
    "monde_mares_grises": (
        "Hand-painted fantasy regional map seen straight from above, like an illustrated atlas plate without any writing. A vast flat salt marsh country with no sea: pale grey-green "
        "reed beds, winding channels of still dark water, mud flats, and many small rectangular white salt evaporation ponds in a grid in the centre right. In the middle, a small "
        "market town built on wooden stilts and boardwalks around a round square. A long raised stone causeway road enters from the bottom left through flooded land, partly "
        "under water. In the upper left a low wooded island with a ruined chapel. On the right a wide slow river with a rope ferry. In the top right corner the land rises into bare "
        "grey hills and a road climbing toward mountains. Scattered dead trees, herons, drifting mist, overcast silver light, muted teal, slate grey, pale ochre and bone white "
        "palette, fine brushwork, high detail, no text, no letters, no labels, no icons, no compass rose, no legend, no border, no frame"),
    "map_chaussee_noyee": MAP + (
        "A raised stone causeway road through a salt marsh at dusk, running across the image from the left edge to the right edge, three squares wide, cobbled, with a broken "
        "gap in its middle where the stones have sunk and dark water flows across, bridged by two loose wooden planks. On both sides shallow still water, mud banks and tall "
        "reed beds. On the causeway: an abandoned two-wheeled salt cart with white salt sacks, a milestone post, a lantern pole. In the water near the lower edge a flat wooden "
        "raft tied to a mooring post, and a half-sunken rowing boat among the reeds. A small dry islet with a dead tree in the upper right. Drifting mist, pale grey-green light." + END),
    "map_foire_aux_sels": MAP + (
        "A market square of a marsh town built on wooden boardwalks, at night, lit by many hanging lanterns. In the exact centre a round stone well with its mouth closed by "
        "heavy wooden boards and chains. Around it a ring of open plank square. Market stalls with striped awnings along the left and right sides, piles of white salt sacks, "
        "barrels, crates, a big wooden weighing scale with two pans on a raised platform at the top centre in front of a timber weighing house with a wide door. A wooden auction "
        "stage with a lectern at the bottom centre. Narrow canals of dark water behind the stalls on both sides with two small footbridges. Wet planks, warm lantern light." + END),
    "map_puits_sans_nom": MAP + (
        "A large natural cavern of white rock salt under a well, lit by cold pale light from above. In the centre a wide round pool of dark brine, and directly above it the round "
        "shaft of the well seen as a circle of light with a rope and a bucket hanging down to the water. Around the pool a wide floor of white salt crust with glittering salt "
        "crystals, six thick white salt pillars, old wooden scaffolding and a ladder against the left wall leading up, a wooden winch with a crank, stacked salt blocks, three "
        "old barrels, a narrow side tunnel leaving by the right edge, shallow channels of brine cut in the floor. Pale teal and white palette." + END),
    "aventure_trois-vagues-3-la-foire-aux-sels": (
        "Wide cinematic establishing illustration for a dark fantasy tabletop adventure cover, hand-painted digital painting, muted teal and slate palette with warm lantern-orange "
        "accents, moody atmospheric, high detail, no text, no title, no letters, no border, no people. A small market town built on wooden stilts in the middle of a misty grey "
        "salt marsh at dusk, strings of lanterns between the houses reflected in the still water, white heaps of salt on the quays, a long half-flooded stone causeway leading to "
        "it in the foreground, herons standing in the reeds"),
    # ---- chapter 4, "Le Chant des Monts-Chauves": bare mountains, a village under the pass, a cave the wind plays like an organ ----
    "monde_monts_chauves": (
        "Hand-painted fantasy regional map seen straight from above, like an illustrated atlas plate without any writing. A country of bare grey mountains with no sea: rocky "
        "ridges and scree, patches of old snow on the highest summits, a deep narrow river gorge crossing from the left edge to the centre with one rope bridge over it, "
        "high pastures of pale grass with tiny stone sheepfolds, one small mountain village of slate-roofed stone houses and a little chapel in a high valley in the centre, a "
        "zigzag mule track climbing from the bottom left corner where a marsh ends, a slate quarry scar on the right, and at the top centre a high pass between two peaks with a "
        "cliff of dark basalt columns. Beyond the pass in the top right corner the land falls toward a hazy lowland. Thin winding tracks link everything. Drifting cloud "
        "shadows, cold clear light, muted slate grey, teal, pale ochre and white palette, fine brushwork, high detail, no text, no letters, no labels, no icons, no compass rose, "
        "no legend, no border, no frame"),
    "map_pont_de_corde": MAP + (
        "A deep mountain gorge crossed by a rope bridge, cold daylight. The gorge runs from the top edge to the bottom edge through the middle of the image as a wide dark chasm "
        "with a thin white torrent far below. One long narrow rope-and-plank bridge crosses it from left to right in the middle, tied to two thick wooden posts on each side. On "
        "the left bank: a rocky mule track coming from the left edge, boulders, a dead pine, a cairn. On the right bank: a small stone toll hut with a slate roof and a door, a "
        "wooden barrier pole across the track, a stack of firewood, two barrels, a campfire ring, the track leaving by the right edge. Grey rock, patches of snow and yellow grass." + END),
    "map_haut_corn": MAP + (
        "The square of a small mountain village on the eve of a winter feast, at dusk. Packed earth and flagstones. In the centre a big unlit bonfire pile of logs and branches. "
        "Three long wooden feast tables with benches around it, lanterns on poles, garlands of fir branches. At the top a small stone chapel with a slate roof, an open porch and a "
        "little empty belfry. On the left a row of three stone houses with slate roofs and wooden doors. On the right a sheepfold with a low dry-stone wall and a wooden gate, a "
        "stone water trough and a well. At the bottom the mule track entering the square between two boulders. Patches of snow, warm lantern light, cold blue shadows." + END),
    "map_orgue_de_pierre": MAP + (
        "A huge natural rock shelter on a mountain pass at night in a storm, open to the sky. Along the top of the image a cliff wall of tall hexagonal dark basalt columns like "
        "the pipes of a giant organ, with three large round wind holes in it, each with a heavy stone shutter slab swung open beside it. In front of the cliff a wide flat floor "
        "of hexagonal basalt paving stones. Three low natural stone ledges like choir steps on the left, in the centre and on the right. In the middle of the floor a carved "
        "standing stone covered with worn letters. A great wooden alpine horn resting on a stand near the bottom left. Along the bottom edge the ragged edge of a precipice with "
        "clouds and a far valley below. A narrow path entering from the right edge. Blowing snow, cold teal light, a few torches planted in the ground." + END),
    "aventure_trois-vagues-4-le-chant-des-monts-chauves": (
        "Wide cinematic establishing illustration for a dark fantasy tabletop adventure cover, hand-painted digital painting, muted teal and slate palette with warm lantern-orange "
        "accents, moody atmospheric, high detail, no text, no title, no letters, no border, no people. A small stone mountain village with slate roofs and warm lit windows under a "
        "high pass at dusk, garlands and lanterns hung between the houses for a feast, and above it, on the pass, a great dark cliff of basalt columns like organ pipes with wind "
        "tearing snow off the ridge, a mule track climbing toward it"),
    # ---- chapter 5, "La Dette du Prévôt": a great harbour city whose lamps go out, the provost's house, the king of lighthouses ----
    "monde_port_lumineux": (
        "Hand-painted fantasy city map seen straight from above, like an illustrated atlas plate without any writing. A large harbour city on a bay at dusk: the sea fills the "
        "bottom third and the right edge, dark teal water with pale surf. A long curved stone quay lined with tiny lit lanterns runs along the water. Behind it, a dense old "
        "town of slate roofs and narrow streets climbing a hill, one large square with a big building with a courtyard, a covered market hall, a small chapel on a headland at "
        "the left, low flooded docks at the bottom left, a city gate and a road leaving at the top toward mountains. Off the coast at the bottom right, on a black rock linked "
        "to the quay by a long thin stone causeway, a very tall white lighthouse. Fishing boats and a few tall ships at anchor. Muted teal and slate palette with tiny warm "
        "orange lights, fine brushwork, high detail, no text, no letters, no labels, no icons, no compass rose, no legend, no border, no frame"),
    "map_quai_des_fanaux": MAP + (
        "A wide stone harbour quay at dusk in the rain. The quay of wet grey flagstones fills the upper two thirds of the image from the left edge to the right edge; dark sea "
        "water fills the bottom third, with a straight stone edge and three iron mooring rings. Along the top edge, the fronts of tall stone houses with slate roofs and closed "
        "doors, and in the middle a wide arched stone gateway with an iron gate. A row of six tall iron street lanterns on posts along the quay, three of them lit and three "
        "dark. A stone fountain basin on the left. A black coach without horses standing on the right. A long stone causeway leaving from the bottom right corner into the sea. "
        "No crates, no barrels, no boats." + END),
    "map_hotel_de_la_prevote": MAP + (
        "The grand study of a harbour official at night, one large rectangular room that fills the whole image, empty of furniture. Dark polished wooden parquet floor with a "
        "big compass rose inlaid in the centre. Walls of dark wood panelling along all four edges. In the top wall a large stone fireplace with a low fire. In the left wall a "
        "tall double door. In the right wall three tall windows with rain on the glass and moonlight falling in. In the bottom wall a small plain door. A long blue carpet "
        "running from the double door to the centre. On the floor in the top left corner a large round table-sized relief model of a coastline with tiny lighthouses. "
        "No desks, no chairs, no shelves, no chests." + END),
    "map_fanal_roi": MAP + (
        "The top of a very tall lighthouse seen from directly above at night in a storm: a large round lantern room with a floor of pale stone slabs, and in its exact centre a "
        "huge unlit brass lamp with a great glass lens, cold and dark. Around the room a ring of tall glass panes in iron frames, two of them broken. Outside the glass, a wide "
        "round outer gallery of wet stone with an iron railing all around. A square open hatch with the top of a spiral staircase near the left side of the room. A heavy iron "
        "bar jammed across the lens. All around the tower, far below, black sea with white wave crests and rain." + END),
    "aventure_trois-vagues-5-la-dette-du-prevot": (
        "Wide cinematic establishing illustration for a dark fantasy tabletop adventure cover, hand-painted digital painting, muted teal and slate palette with warm lantern-orange "
        "accents, moody atmospheric, high detail, no text, no title, no letters, no border, no people. A great harbour city at night seen from the sea, hundreds of small lanterns "
        "along its quays going dark one after another, and in front of it on a black rock a very tall white lighthouse whose lamp is unlit, enormous waves rising around it, "
        "storm clouds, one last lit window high in the tower"),
}
SIZES = {"aventure_trois-vagues-2-le-silence-de-l-abbaye": (1344, 768), "aventure_trois-vagues-3-la-foire-aux-sels": (1344, 768), "aventure_trois-vagues-4-le-chant-des-monts-chauves": (1344, 768), "aventure_trois-vagues-5-la-dette-du-prevot": (1344, 768)}


def one(name):
    if (ART / f"{name}.jpg").exists() or (ART / f"{name}.png").exists():
        return name, "kept"
    try:
        gen_art.generate(name, *SIZES.get(name, (1536, 1024)), PICTURES[name])
        return name, "made"
    except Exception as e:
        return name, f"FAILED {type(e).__name__}: {e}"


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as pool:
        for name, what in pool.map(one, sys.argv[1:] or list(PICTURES)):
            print(name, what, flush=True)
