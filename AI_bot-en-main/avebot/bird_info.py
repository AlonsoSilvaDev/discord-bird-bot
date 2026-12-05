"""Information the bot gives so people can help birds without harming them."""

# Below this confidence the bot does not give advice, to avoid wrong information
MIN_CONFIDENCE = 0.70

# The keys must match the names in labels.txt
BIRDS = {
    "Sparrow": {
        "name": "un **gorrión**",
        "give": "alpiste, mijo o avena sin sal, y agua limpia",
        "avoid": "pan, comida salada, dulces y frituras",
        "help": "planta arbustos nativos y no uses pesticidas: los insectos alimentan a sus crías",
        "fact": "los gorriones se bañan en agua y en tierra para limpiar sus plumas",
    },
    "Pigeon": {
        "name": "una **paloma**",
        "give": "granos sin sal, como trigo o maíz partido, y agua limpia",
        "avoid": "pan, comida salada, dulces y chocolate",
        "help": "revisa si en tu ciudad se permite alimentarlas y lávate las manos si tocas algo cercano a ellas",
        "fact": "las palomas pueden orientarse y volver a casa desde muy lejos",
    },
}


def build_reply(class_name, confidence):
    percent = f"{confidence:.0%}"
    if confidence < MIN_CONFIDENCE:
        return (f"🤔 No estoy seguro ({percent} de confianza). "
                "Prueba con otra foto donde el ave se vea de cerca y con buena luz.")

    if class_name == "NoBird":
        return f"🔍 No veo un gorrión ni una paloma ({percent} de confianza). Prueba con otra foto."

    bird = BIRDS.get(class_name)
    if bird is None:
        return f"🐦 Resultado: **{class_name}** ({percent} de confianza)"

    return (f"🐦 Es {bird['name']} ({percent} de confianza)\n"
            f"✅ **Qué darle:** {bird['give']}\n"
            f"❌ **Qué evitar:** {bird['avoid']}\n"
            f"🌱 **Cómo ayudar:** {bird['help']}\n"
            f"💡 **Dato curioso:** {bird['fact']}")
