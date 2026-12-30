"""Traits for a small platform feeder. Values are simulation parameters, not survey estimates."""

from typing import NamedTuple


class Species(NamedTuple):
    name: str
    look: str  # plumage pattern
    palette: str  # crown, breast, back, folded wing
    diet: str  # sunflower, nyjer, suet, mealworms (s n t m)
    rate: float  # platform affinity
    size: int  # sprite width class
    seconds: int  # typical stop


FOODS = {"s": "Black oil sunflower", "n": "Nyjer", "t": "Suet", "m": "Mealworms", "-": "Empty tray"}
BIRDS = {}


def add(scientific, name, look, colors, diet, rate, size=46, seconds=26):
    BIRDS[scientific] = Species(name, look, colors, diet, rate, size, seconds)


# Palette codes are defined in art.py. The drawings emphasize field marks, often adult male.
add("Cardinalis cardinalis", "Northern Cardinal", "cardinal", "RRRD", "s", 1.1, 54, 38)
add("Poecile atricapillus", "Black-capped Chickadee", "chick", "KWCX", "stm", 1.65, 39, 10)
add("Poecile carolinensis", "Carolina Chickadee", "chick", "KWGX", "stm", 1.45, 37, 10)
add("Poecile rufescens", "Chestnut-backed Chickadee", "chest", "KWUX", "stm", 1.4, 37, 11)
add("Poecile gambeli", "Mountain Chickadee", "mountain", "KWGX", "st", 1.2, 39, 12)
add("Baeolophus bicolor", "Tufted Titmouse", "tit", "CWCX", "stm", 1.34, 42, 13)
add("Baeolophus inornatus", "Oak Titmouse", "tit", "BEBB", "st", 1.05, 41, 13)
add("Baeolophus atricristatus", "Black-crested Titmouse", "tit", "KWCX", "st", 1.05, 41, 13)
add("Sitta carolinensis", "White-breasted Nuthatch", "nuthatch", "KWCC", "stm", 1.1, 41, 12)
add("Sitta canadensis", "Red-breasted Nuthatch", "stripe", "KACC", "stm", 1, 38, 12)
add("Dryobates pubescens", "Downy Woodpecker", "downy", "KWKK", "stm", 0.92, 43, 29)
add("Leuconotopicus villosus", "Hairy Woodpecker", "hairy", "KWKK", "stm", 0.64, 52, 32)
add("Melanerpes carolinus", "Red-bellied Woodpecker", "zebra", "REXK", "stm", 0.75, 55, 23)
add("Melanerpes erythrocephalus", "Red-headed Woodpecker", "pied", "RWKK", "stm", 0.24, 53)
add("Melanerpes formicivorus", "Acorn Woodpecker", "acorn", "RWKK", "st", 0.38, 52)
add("Melanerpes uropygialis", "Gila Woodpecker", "zebra", "BEXK", "st", 0.52, 51)
add("Colaptes auratus", "Northern Flicker", "flicker", "GEUB", "tm", 0.18, 55)
add("Cyanocitta cristata", "Blue Jay", "jay", "LWLB", "st", 0.8, 58, 21)
add("Cyanocitta stelleri", "Steller’s Jay", "jay", "KJXJ", "st", 0.86, 57, 19)
add("Aphelocoma californica", "California Scrub-Jay", "scrub", "LECJ", "st", 0.76, 57, 19)
add("Aphelocoma woodhouseii", "Woodhouse’s Scrub-Jay", "scrub", "LECJ", "st", 0.69, 57, 18)
add("Junco hyemalis", "Dark-eyed Junco", "junco", "XXGG", "sn", 0.74, 42)
add("Zenaida macroura", "Mourning Dove", "dove", "BEAB", "s", 0.6, 55, 48)
add("Zenaida asiatica", "White-winged Dove", "dove", "BEGB", "s", 0.62, 55, 48)
add("Haemorhous mexicanus", "House Finch", "finch", "RPUB", "sn", 1.43, 42, 46)
add("Haemorhous purpureus", "Purple Finch", "finch", "PPUD", "sn", 0.95, 43, 43)
add("Spinus tristis", "American Goldfinch", "gold", "KYYK", "ns", 1.39, 40, 50)
add("Spinus psaltria", "Lesser Goldfinch", "gold", "KYOX", "ns", 1.21, 38, 41)
add("Spinus pinus", "Pine Siskin", "siskin", "BEBX", "ns", 1.14, 39, 37)
add("Acanthis flammea", "Redpoll", "redpoll", "RPEB", "ns", 0.96, 39, 31)
add("Hesperiphona vespertina", "Evening Grosbeak", "gros", "BYYK", "s", 0.95, 51, 38)
add("Pinicola enucleator", "Pine Grosbeak", "finch", "PPGG", "s", 0.31, 50)
add("Pheucticus ludovicianus", "Rose-breasted Grosbeak", "rose", "KRKK", "s", 0.79, 49, 32)
add("Pheucticus melanocephalus", "Black-headed Grosbeak", "pied", "KAKK", "s", 0.79, 49, 30)
add("Passerina cyanea", "Indigo Bunting", "plain", "LLLJ", "sn", 0.49, 40)
add("Passerina ciris", "Painted Bunting", "plain", "JROL", "s", 0.3, 41)
add("Passer domesticus", "House Sparrow", "sparrow", "GEUB", "sn", 1.24, 42, 37)
add("Passer montanus", "Eurasian Tree Sparrow", "sparrow", "UEUB", "sn", 1.21, 40, 32)
add("Zonotrichia albicollis", "White-throated Sparrow", "white", "KEBB", "s", 0.53, 45)
add("Zonotrichia leucophrys", "White-crowned Sparrow", "white", "KGUB", "s", 0.5, 45)
add("Zonotrichia atricapilla", "Golden-crowned Sparrow", "goldcrown", "KEBB", "s", 0.5, 45)
add("Spizelloides arborea", "American Tree Sparrow", "rust", "UEBB", "s", 0.63, 43)
add("Spizella passerina", "Chipping Sparrow", "rust", "UGBB", "s", 0.71, 40)
add("Melospiza melodia", "Song Sparrow", "streak", "BEBU", "s", 0.47, 43)
add("Passerella iliaca", "Fox Sparrow", "streak", "UEUU", "s", 0.36, 45)
add("Pipilo erythrophthalmus", "Eastern Towhee", "towhee", "KAKK", "s", 0.3, 49)
add("Pipilo maculatus", "Spotted Towhee", "towhee", "KAKK", "s", 0.37, 49)
add("Agelaius phoeniceus", "Red-winged Blackbird", "redwing", "KKKK", "s", 0.32, 50)
add("Quiscalus quiscula", "Common Grackle", "plain", "JXXK", "st", 0.46, 54)
add("Molothrus ater", "Brown-headed Cowbird", "plain", "BKKK", "s", 0.42, 47)
add("Sturnus vulgaris", "European Starling", "starling", "HXHK", "tm", 0.63, 49, 42)
add("Turdus migratorius", "American Robin", "robin", "KAGX", "m", 0.15, 50)
add("Sialia sialis", "Eastern Bluebird", "robin", "LALL", "m", 0.43, 44)
add("Sialia mexicana", "Western Bluebird", "robin", "LAUL", "m", 0.39, 43)
add("Sialia currucoides", "Mountain Bluebird", "plain", "LLCL", "m", 0.21, 43)
add("Thryothorus ludovicianus", "Carolina Wren", "wren", "UAUU", "tm", 0.49, 40, 14)
add("Thryomanes bewickii", "Bewick’s Wren", "wren", "BEBB", "tm", 0.41, 39, 15)
add("Troglodytes aedon", "Northern House Wren", "wren", "BEBU", "m", 0.16, 37, 14)
add("Mimus polyglottos", "Northern Mockingbird", "bar", "GGGX", "tm", 0.19, 50)
add("Dumetella carolinensis", "Gray Catbird", "plain", "XGGG", "m", 0.15, 48)
add("Icterus galbula", "Baltimore Oriole", "pied", "KAKK", "tm", 0.21, 47)
add("Icterus bullockii", "Bullock’s Oriole", "stripe", "KAKK", "tm", 0.26, 47)
add("Lophophanes cristatus", "European Crested Tit", "tit", "GEGB", "st", 0.75, 38)
add("Parus major", "Great Tit", "great", "KYOC", "stm", 1.45, 40, 13)
add("Parus minor", "Japanese Tit", "great", "KWOC", "stm", 1.3, 40, 13)
add("Parus cinereus", "Cinereous Tit", "great", "KWGG", "stm", 1.3, 40, 13)
add("Cyanistes caeruleus", "Eurasian Blue Tit", "bluetit", "LYOL", "stm", 1.46, 37, 12)
add("Periparus ater", "Coal Tit", "chick", "KEGG", "st", 1.18, 36, 10)
add("Poecile palustris", "Marsh Tit", "chick", "KEBB", "st", 1.2, 37, 10)
add("Aegithalos caudatus", "Long-tailed Tit", "white", "KWPX", "t", 0.44, 41, 13)
add("Erithacus rubecula", "European Robin", "euro", "BABB", "mt", 0.74, 41, 23)
add("Sitta europaea", "Eurasian Nuthatch", "stripe", "CACC", "st", 1.1, 41, 13)
add("Dendrocopos major", "Great Spotted Woodpecker", "downy", "KEKK", "st", 0.72, 51, 29)
add("Carduelis carduelis", "European Goldfinch", "redface", "KWBK", "ns", 1.2, 39, 42)
add("Spinus spinus", "Eurasian Siskin", "gold", "KYOK", "ns", 1, 39, 38)
add("Fringilla coelebs", "Common Chaffinch", "finch", "CPUX", "s", 0.95, 42, 35)
add("Chloris chloris", "European Greenfinch", "siskin", "OOOG", "s", 1.11, 43, 43)
add("Pyrrhula pyrrhula", "Eurasian Bullfinch", "bar", "KPGK", "s", 0.68, 43)
add("Turdus merula", "Common Blackbird", "black", "KKKK", "mt", 0.28, 51)
add("Streptopelia decaocto", "Eurasian Collared-Dove", "collar", "GEGG", "s", 0.58, 55, 43)
add("Columba palumbus", "Common Wood-Pigeon", "dove", "CPCC", "s", 0.36, 57)
add("Columba livia", "Rock Pigeon", "pigeon", "CHGX", "s", 0.24, 54)
add("Psittacula krameri", "Rose-ringed Parakeet", "parrot", "IOIO", "s", 0.81, 57)
add("Pica pica", "Eurasian Magpie", "pied", "KWKK", "st", 0.23, 56)
add("Chloris sinica", "Oriental Greenfinch", "siskin", "OEBB", "s", 1.08, 42)
add("Spilopelia chinensis", "Spotted Dove", "collar", "BEBB", "s", 0.58, 51)
add("Acridotheres tristis", "Common Myna", "myna", "KUBB", "m", 0.54, 49)
add("Pycnonotus cafer", "Red-vented Bulbul", "tit", "KGBB", "m", 0.31, 47)
add("Copsychus saularis", "Oriental Magpie-Robin", "pied", "KKKK", "m", 0.4, 46)
add("Zosterops japonicus", "Warbling White-eye", "ring", "OYOO", "m", 0.21, 36)
add("Spodiopsar cineraceus", "White-cheeked Starling", "chick", "XGGX", "m", 0.29, 48)
add("Platycercus eximius", "Eastern Rosella", "parrot", "RYOL", "s", 0.64, 54)
add("Platycercus elegans", "Crimson Rosella", "parrot", "RRKJ", "s", 0.67, 55)
add("Eolophus roseicapilla", "Galah", "parrot", "PPGG", "s", 0.58, 55)
add("Ocyphaps lophotes", "Crested Pigeon", "tit", "GGGB", "s", 0.5, 52)
add("Gymnorhina tibicen", "Australian Magpie", "pied", "KKWK", "m", 0.24, 59)
add("Zosterops lateralis", "Silvereye", "ring", "OYGO", "m", 0.3, 36)
add("Taeniopygia castanotis", "Australian Zebra Finch", "finch", "GEBB", "sn", 0.7, 36)
add("Passer melanurus", "Cape Sparrow", "sparrow", "KEUB", "s", 0.88, 41)
add("Streptopelia capicola", "Ring-necked Dove", "collar", "BEBB", "s", 0.57, 52)
add("Ploceus velatus", "Southern Masked Weaver", "cardinal", "YYOO", "s", 0.86, 43)
add("Pycnonotus barbatus", "Common Bulbul", "plain", "KGBB", "m", 0.29, 45)
add("Zonotrichia capensis", "Rufous-collared Sparrow", "white", "GEUB", "s", 0.65, 42)
add("Sicalis flaveola", "Saffron Finch", "plain", "AYYO", "sn", 1.1, 41)
add("Zenaida auriculata", "Eared Dove", "dove", "BEGB", "s", 0.66, 53)
add("Tangara sayaca", "Sayaca Tanager", "plain", "CCCL", "m", 0.26, 42)
add("Thraupis episcopus", "Blue-gray Tanager", "plain", "CCCL", "m", 0.31, 42)
add("Columbina talpacoti", "Ruddy Ground Dove", "dove", "GUBU", "s", 0.61, 43)
add("Turdus rufiventris", "Rufous-bellied Thrush", "robin", "BABB", "m", 0.25, 49)
add("Myiopsitta monachus", "Monk Parakeet", "parrot", "IGIO", "s", 0.71, 53)
ALIASES = {
    "Dryobates villosus": "Leuconotopicus villosus",
    "Picoides villosus": "Leuconotopicus villosus",
    "Picoides pubescens": "Dryobates pubescens",
    "Thraupis sayaca": "Tangara sayaca",
    "Alexandrinus krameri": "Psittacula krameri",
    "Spinus flammea": "Acanthis flammea",
}

# Ranges come from the local survey. These sets describe the scenes a species can visit.
HABITAT_BIRDS = {
    "yard": set(BIRDS),
    "woods": {
        k
        for k in BIRDS
        if k.split()[0]
        in {
            "Poecile",
            "Baeolophus",
            "Sitta",
            "Dryobates",
            "Leuconotopicus",
            "Melanerpes",
            "Colaptes",
            "Turdus",
            "Pipilo",
            "Cyanocitta",
            "Thryothorus",
            "Troglodytes",
            "Parus",
            "Cyanistes",
            "Periparus",
            "Lophophanes",
            "Aegithalos",
            "Erithacus",
            "Dendrocopos",
            "Fringilla",
            "Pyrrhula",
            "Zosterops",
            "Platycercus",
            "Psittacula",
            "Gymnorhina",
            "Thraupis",
            "Tangara",
            "Cardinalis",
            "Sialia",
            "Pheucticus",
            "Thryomanes",
            "Icterus",
            "Dumetella",
            "Pycnonotus",
            "Copsychus",
        }
    },
    "pond": set(),
    "shore": set(),
    "sea": set(),
}


def wild(key, name, look, sites, weight=1, seconds=65, colors="WCCC", size=48):
    add(key, name, look, colors, "", weight, size, seconds)
    for site in sites.split():
        HABITAT_BIRDS[site].add(key)


for code, title in [
    ("olor", "Mute"),
    ("columbianus", "Tundra"),
    ("buccinator", "Trumpeter"),
    ("cygnus", "Whooper"),
    ("atratus", "Black"),
    ("melancoryphus", "Black-necked"),
]:
    wild("Cygnus " + code, title + " Swan", "swan", "pond", 0.69, 110)
for key, name in [
    ("Branta canadensis", "Canada Goose"),
    ("Branta hutchinsii", "Cackling Goose"),
    ("Anser anser", "Graylag Goose"),
    ("Anser caerulescens", "Snow Goose"),
    ("Alopochen aegyptiaca", "Egyptian Goose"),
]:
    wild(key, name, "goose", "pond shore", 0.87, 84)
for key, name in [
    ("Anas platyrhynchos", "Mallard"),
    ("Anas rubripes", "American Black Duck"),
    ("Aix sponsa", "Wood Duck"),
    ("Aix galericulata", "Mandarin Duck"),
    ("Aythya fuligula", "Tufted Duck"),
    ("Anas superciliosa", "Pacific Black Duck"),
    ("Anas poecilorhyncha", "Indian Spot-billed Duck"),
    ("Anas zonorhyncha", "Eastern Spot-billed Duck"),
    ("Mareca americana", "American Wigeon"),
    ("Bucephala albeola", "Bufflehead"),
    ("Bucephala clangula", "Common Goldeneye"),
    ("Mergus merganser", "Common Merganser"),
    ("Lophodytes cucullatus", "Hooded Merganser"),
    ("Fulica americana", "American Coot"),
    ("Fulica atra", "Eurasian Coot"),
]:
    wild(key, name, "duck", "pond", 1.15)
for key, name in [
    ("Ardea herodias", "Great Blue Heron"),
    ("Ardea alba", "Great Egret"),
    ("Ardea cinerea", "Gray Heron"),
    ("Egretta garzetta", "Little Egret"),
    ("Egretta thula", "Snowy Egret"),
    ("Ardea intermedia", "Intermediate Egret"),
]:
    wild(key, name, "heron", "pond shore", 0.7, 78)
for key, name in [
    ("Larus delawarensis", "Ring-billed Gull"),
    ("Larus argentatus", "European Herring Gull"),
    ("Larus smithsonianus", "American Herring Gull"),
    ("Larus marinus", "Great Black-backed Gull"),
    ("Larus occidentalis", "Western Gull"),
    ("Larus glaucescens", "Glaucous-winged Gull"),
    ("Larus dominicanus", "Kelp Gull"),
    ("Larus fuscus", "Lesser Black-backed Gull"),
    ("Chroicocephalus novaehollandiae", "Silver Gull"),
    ("Chroicocephalus ridibundus", "Black-headed Gull"),
    ("Chroicocephalus philadelphia", "Bonaparte’s Gull"),
    ("Leucophaeus atricilla", "Laughing Gull"),
    ("Larus californicus", "California Gull"),
    ("Sterna hirundo", "Common Tern"),
    ("Hydroprogne caspia", "Caspian Tern"),
]:
    wild(key, name, "gull", "shore sea", 1.05, 44)
for key, name in [
    ("Calidris alba", "Sanderling"),
    ("Actitis macularius", "Spotted Sandpiper"),
    ("Actitis hypoleucos", "Common Sandpiper"),
    ("Calidris pusilla", "Semipalmated Sandpiper"),
    ("Calidris alpina", "Dunlin"),
    ("Calidris minutilla", "Least Sandpiper"),
    ("Charadrius vociferus", "Killdeer"),
]:
    wild(key, name, "wader", "shore", 1, 27)
for key, name in [
    ("Phoebastria nigripes", "Black-footed Albatross"),
    ("Phoebastria immutabilis", "Laysan Albatross"),
    ("Diomedea exulans", "Wandering Albatross"),
    ("Morus bassanus", "Northern Gannet"),
    ("Morus serrator", "Australasian Gannet"),
    ("Thalassarche melanophris", "Black-browed Albatross"),
]:
    wild(key, name, "ocean", "sea", 1, 45)
for key, name in [
    ("Strix varia", "Barred Owl"),
    ("Bubo virginianus", "Great Horned Owl"),
    ("Megascops asio", "Eastern Screech-Owl"),
    ("Strix aluco", "Tawny Owl"),
    ("Tyto alba", "Western Barn Owl"),
    ("Aegolius acadicus", "Northern Saw-whet Owl"),
    ("Asio otus", "Long-eared Owl"),
    ("Ninox boobook", "Australian Boobook"),
]:
    wild(key, name, "owl", "woods", 0.2, 55)
wild("Dryocopus pileatus", "Pileated Woodpecker", "downy", "woods", 0.64, 42, "KKKK", 56)
wild("Corvus brachyrhynchos", "American Crow", "plain", "woods", 0.53, 36, "KKKK", 56)
wild("Corvus corax", "Common Raven", "plain", "woods", 0.33, 36, "KXKK", 57)
wild("Corvus corone", "Carrion Crow", "plain", "woods", 0.4, 36, "KKKK", 56)
wild("Buteo jamaicensis", "Red-tailed Hawk", "hawk", "woods", 0.13, 58, "BEBU", 57)
wild("Buteo buteo", "Common Buzzard", "hawk", "woods", 0.14, 61, "BEBB", 57)
wild("Astur cooperii", "Cooper’s Hawk", "hawk", "woods", 0.12, 39, "XACX", 54)
wild("Accipiter nisus", "Eurasian Sparrowhawk", "hawk", "woods", 0.12, 43, "XACX", 52)


# The local observation feed determines range. This table controls only how and
# where an observed species can appear, including birds that never use a tray.
HABITAT_BIRDS["field"] = {
    "Zenaida macroura",
    "Sialia sialis",
    "Sialia mexicana",
    "Sialia currucoides",
    "Colaptes auratus",
    "Spinus tristis",
    "Spizella passerina",
    "Melospiza melodia",
    "Molothrus ater",
    "Agelaius phoeniceus",
    "Passerina cyanea",
    "Passerina ciris",
    "Sturnus vulgaris",
    "Buteo jamaicensis",
    "Corvus corax",
    "Corvus brachyrhynchos",
    "Mimus polyglottos",
    "Charadrius vociferus",
    "Pipilo maculatus",
}
HABITAT_BIRDS["pond"].update({"Agelaius phoeniceus", "Larus delawarensis", "Larus smithsonianus"})
ALIASES.update(
    {
        "Troglodytes pacificus": "Nannus pacificus",
        "Troglodytes hiemalis": "Nannus hiemalis",
        "Phalacrocorax auritus": "Nannopterum auritum",
        "Phalacrocorax brasilianus": "Nannopterum brasilianum",
        "Dryobates borealis": "Leuconotopicus borealis",
        "Leuconotopicus scalaris": "Dryobates scalaris",
        "Accipiter cooperii": "Astur cooperii",
        "Bubulcus ibis": "Ardea ibis",
        "Lonchura oryzivora": "Padda oryzivora",
        "Vestiaria coccinea": "Drepanis coccinea",
        "Anas clypeata": "Spatula clypeata",
        "Anas discors": "Spatula discors",
        "Anas strepera": "Mareca strepera",
        "Anas americana": "Mareca americana",
    }
)
REGIONAL = set()
SWIMMERS = {"duck", "goose", "swan", "loon", "grebe", "pelican", "cormorant", "auk", "ocean"}
DUCK_COLORS = {}


def load_regional():
    from pathlib import Path

    sites = dict(y="yard", w="woods", p="pond", c="shore", s="sea", f="field")
    for line in Path(__file__).with_name("regional.txt").read_text(encoding="utf8").splitlines():
        if not line or line.startswith("#"):
            continue
        key, name, look, colors, codes, width, *options = line.split("|")
        if key in BIRDS or key in ALIASES:
            raise ValueError(f"Duplicate taxon {key}")
        diet = options[0] if options else ""
        if look in ("goose", "duck"):
            DUCK_COLORS[key] = colors
            colors = colors[1] + colors[3] + colors[2] * 2
        rate, seconds = 0.76, 29
        if look in SWIMMERS:
            rate, seconds = 0.88, 71
        elif look in ("hawk", "owl"):
            rate, seconds = 0.17, 57
        elif look == "hummer":
            rate, seconds = 0.34, 11
        elif look in ("heron", "crane", "ibis", "spoonbill", "stork"):
            rate, seconds = 0.57, 63
        elif look in ("grouse", "quail", "road", "turkey", "fowl"):
            rate, seconds = 0.41, 37
        elif "y" in codes and not diet:
            rate, seconds = 0.34, 20
        add(key, name, look, colors, diet, rate, int(width), seconds)
        REGIONAL.add(key)
        for site in codes:
            HABITAT_BIRDS[sites[site]].add(key)


load_regional()
# Snowy, hawk and pygmy owls frequently hunt by day. Burrowing and short-eared
# owls may also turn up during daylight. They are not limited to the night pool.
DAY_OWLS = {"Bubo scandiacus", "Surnia ulula", "Glaucidium gnoma", "Athene cunicularia", "Asio flammeus"}
NOCTURNAL = {k for k, b in BIRDS.items() if b.look == "owl"} - DAY_OWLS
