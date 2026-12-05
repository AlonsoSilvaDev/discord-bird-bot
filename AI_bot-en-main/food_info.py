"""Food that is safe or dangerous for each animal, used by the $comida command."""

from bird_info import BIRDS

FOODS = {
    "Perro": {
        "emoji": "🐶",
        "yes": "alimento para perros, pollo cocido sin huesos ni sal, zanahoria y manzana sin semillas",
        "no": "chocolate, uvas y pasas, cebolla, ajo, productos con xilitol, huesos cocidos y alcohol",
    },
    "Gato": {
        "emoji": "🐱",
        "yes": "alimento para gatos y pollo o pavo cocido sin huesos, sal ni condimentos",
        "no": "chocolate, cebolla, ajo, uvas y pasas, café y alcohol",
    },
    "Conejo": {
        "emoji": "🐰",
        "yes": "mucho heno (es su comida principal), cilantro, lechuga romana y un poco de zanahoria como premio",
        "no": "chocolate, pan, dulces, cebolla, ajo, palta y lechuga iceberg",
    },
    "Hámster": {
        "emoji": "🐹",
        "yes": "alimento para hámster y trozos pequeños de pepino, zanahoria o manzana sin semillas",
        "no": "chocolate, cebolla, ajo, cítricos, dulces y comida salada",
    },
    # The birds reuse the same information that $check gives
    "Gorrión": {"emoji": "🐦", "yes": BIRDS["Sparrow"]["give"], "no": BIRDS["Sparrow"]["avoid"]},
    "Paloma": {"emoji": "🕊️", "yes": BIRDS["Pigeon"]["give"], "no": BIRDS["Pigeon"]["avoid"]},
}
