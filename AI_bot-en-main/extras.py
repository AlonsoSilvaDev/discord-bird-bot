"""Extra commands: information, local time, server data, ideas, challenges and games."""
import datetime as dt
import random
import unicodedata
from zoneinfo import ZoneInfo

import discord
from discord.ext import commands

from food_info import FOODS

# Country -> list of (place, time zone). Large countries have several places.
COUNTRIES = {
    "Argentina": [("Buenos Aires", "America/Argentina/Buenos_Aires")],
    "Bolivia": [("La Paz", "America/La_Paz")],
    "Brasil": [("Brasilia", "America/Sao_Paulo"), ("Manaos", "America/Manaus")],
    "Chile": [("Santiago", "America/Santiago"), ("Isla de Pascua", "Pacific/Easter")],
    "Colombia": [("Bogotá", "America/Bogota")],
    "Costa Rica": [("San José", "America/Costa_Rica")],
    "Cuba": [("La Habana", "America/Havana")],
    "Ecuador": [("Quito", "America/Guayaquil"), ("Galápagos", "Pacific/Galapagos")],
    "El Salvador": [("San Salvador", "America/El_Salvador")],
    "Guatemala": [("Ciudad de Guatemala", "America/Guatemala")],
    "Honduras": [("Tegucigalpa", "America/Tegucigalpa")],
    "México": [("Ciudad de México", "America/Mexico_City"), ("Cancún", "America/Cancun"),
               ("Tijuana", "America/Tijuana")],
    "Nicaragua": [("Managua", "America/Managua")],
    "Panamá": [("Ciudad de Panamá", "America/Panama")],
    "Paraguay": [("Asunción", "America/Asuncion")],
    "Perú": [("Lima", "America/Lima")],
    "Puerto Rico": [("San Juan", "America/Puerto_Rico")],
    "República Dominicana": [("Santo Domingo", "America/Santo_Domingo")],
    "Uruguay": [("Montevideo", "America/Montevideo")],
    "Venezuela": [("Caracas", "America/Caracas")],
    "Estados Unidos": [("Nueva York", "America/New_York"), ("Chicago", "America/Chicago"),
                       ("Los Ángeles", "America/Los_Angeles")],
    "Canadá": [("Toronto", "America/Toronto"), ("Vancouver", "America/Vancouver")],
    "España": [("Madrid", "Europe/Madrid"), ("Canarias", "Atlantic/Canary")],
    "Portugal": [("Lisboa", "Europe/Lisbon")],
    "Francia": [("París", "Europe/Paris")],
    "Italia": [("Roma", "Europe/Rome")],
    "Alemania": [("Berlín", "Europe/Berlin")],
    "Reino Unido": [("Londres", "Europe/London")],
    "Rusia": [("Moscú", "Europe/Moscow"), ("Vladivostok", "Asia/Vladivostok")],
    "Egipto": [("El Cairo", "Africa/Cairo")],
    "Sudáfrica": [("Johannesburgo", "Africa/Johannesburg")],
    "India": [("Nueva Delhi", "Asia/Kolkata")],
    "China": [("Pekín", "Asia/Shanghai")],
    "Japón": [("Tokio", "Asia/Tokyo")],
    "Corea del Sur": [("Seúl", "Asia/Seoul")],
    "Australia": [("Sídney", "Australia/Sydney"), ("Perth", "Australia/Perth")],
    "Nueva Zelanda": [("Auckland", "Pacific/Auckland")],
}

FACTS = [
    "Los pulpos tienen tres corazones.",
    "Las abejas se comunican la ubicación de las flores bailando.",
    "Un día en Venus dura más que su año.",
    "Los colibríes pueden volar hacia atrás.",
    "El corazón de una ballena azul pesa más de 100 kilos.",
    "La miel bien guardada puede durar años sin echarse a perder.",
    "Los koalas tienen huellas dactilares parecidas a las humanas.",
    "La luz del Sol tarda unos 8 minutos en llegar a la Tierra.",
    "Las jirafas tienen siete vértebras en el cuello, igual que las personas.",
    "Los flamencos son rosados por los alimentos que comen.",
    "El desierto de Atacama, en Chile, es uno de los lugares más secos del mundo.",
    "Las nutrias marinas se toman de las patas para no separarse al dormir.",
]

IDEAS = [
    "Haz un comedero para aves con una botella reciclada.",
    "Crea un diario con fotos de las aves que veas en tu barrio.",
    "Planta una semilla en un vaso y anota cómo crece.",
    "Organiza una limpieza de tu plaza con amigos.",
    "Aprende a cocinar una receta sencilla con tu familia.",
    "Diseña un afiche para cuidar a los animales.",
    "Programa un juego pequeño en Python.",
    "Haz una alcancía y define una meta de ahorro.",
    "Ordena tu escritorio y dona lo que ya no uses.",
    "Escribe un cuento corto donde el protagonista sea un animal.",
]

CHALLENGES = [
    "Toma una foto de un ave y súbela con $check.",
    "Pasa una hora sin mirar el celular.",
    "Toma un vaso de agua ahora mismo.",
    "Camina 15 minutos al aire libre.",
    "Aprende 5 palabras nuevas en otro idioma.",
    "Dile algo amable a una persona hoy.",
    "Separa la basura reciclable de tu casa.",
    "Lee 10 páginas de un libro.",
    "Haz 10 sentadillas, si tu salud te lo permite.",
    "Dibuja un animal en menos de 3 minutos.",
]

JOKES = [
    "¿Qué hace una abeja en el gimnasio? ¡Zum-ba!",
    "¿Cuál es el colmo de un electricista? Que su hijo no le siga la corriente.",
    "¿Qué le dice un pez a otro? Nada.",
    "¿Por qué el libro de matemáticas está triste? Porque tiene muchos problemas.",
    "¿Qué le dice un semáforo a otro? No me mires, que me estoy cambiando.",
    "¿Cómo se despiden los químicos? Ácido un placer.",
    "¿Qué hace un pato con una pata? Cojea.",
    "¿Cuál es el animal más antiguo? La cebra, porque está en blanco y negro.",
    "¿Qué le dice el cero al ocho? ¡Bonito cinturón!",
    "¿Por qué los pájaros vuelan hacia el sur? Porque caminando tardarían mucho.",
]

TIPS = [
    "Duerme bien: descansar ayuda a concentrarte.",
    "Divide las tareas grandes en pasos pequeños.",
    "Usa una contraseña distinta en cada cuenta.",
    "Nunca compartas tu contraseña ni el token de tu bot.",
    "Haz pausas cortas cuando estudies o programes.",
    "Antes de abrir un enlace, revisa quién lo envió.",
    "Apaga las luces que no estés usando.",
    "Si algo no te sale, pide ayuda y explica qué intentaste.",
    "No des pan a las aves: no las alimenta bien.",
    "Guarda copias de tus trabajos importantes.",
]

HELP = """🤖 **¿Qué puedo hacer?**

📚 **Información**
`$hora` — elige un país en un menú y mira su hora (o escribe `$hora chile`)
`$paises` — países disponibles
`$servidor` — datos del servidor
`$usuario` — tus datos
`$dato` — dato curioso
`$consejo` — consejo útil

🎯 **Diversión**
`$idea` — una idea para hacer
`$reto` — un reto
`$chiste` — un chiste
`$dado` — lanza un dado
`$moneda` — lanza una moneda

🐾 **Animales**
`$check` + foto — reconoce un gorrión o una paloma y te dice cómo ayudar
`$comida perro` — qué puede comer un animal y qué le hace daño
`$micoleccion` — tu diario de aves y tus puntos
`$ranking` — quién ha sumado más puntos en el servidor
`$duck` `$dog` `$cat` `$fox` — fotos de animales

`$ayuda` — muestra este menú"""


def normalize(text):
    """Lower case and without accents, so "Perú", "PERU" and "peru" match."""
    decomposed = unicodedata.normalize("NFD", text.strip().lower())
    return "".join(c for c in decomposed if unicodedata.category(c) != "Mn")


def time_message(country, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    wanted = normalize(country)
    for name, places in COUNTRIES.items():
        if normalize(name) == wanted:
            lines = [f"🕒 **Hora en {name}**"]
            for place, zone in places:
                local = now.astimezone(ZoneInfo(zone))
                lines.append(f"{place}: **{local:%H:%M:%S}** ({local:%d/%m/%Y})")
            return "\n".join(lines)
    return "No conozco ese país. Mira la lista con `$paises`."


def food_message(animal):
    wanted = normalize(animal)
    for name, food in FOODS.items():
        if normalize(name) == wanted:
            return (f"{food['emoji']} **Alimentación: {name}**\n"
                    f"✅ **Puede comer:** {food['yes']}\n"
                    f"❌ **Nunca:** {food['no']}\n"
                    "💧 Siempre con agua limpia\n"
                    "⚠️ Si comió algo peligroso o se siente mal, llama a un veterinario")
    return "No tengo información de ese animal. Escribe `$comida` para ver la lista."


class CountrySelect(discord.ui.Select):
    """Drop-down list of countries; shows the time of the chosen one."""

    def __init__(self, placeholder, countries):
        options = [discord.SelectOption(label=name) for name in countries]
        super().__init__(placeholder=placeholder, options=options)

    async def callback(self, interaction):
        await interaction.response.edit_message(content=time_message(self.values[0]))


class CountryView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=180)
        self.message = None
        # Discord allows at most 25 options per list, so the countries go in two lists
        names = list(COUNTRIES)
        split = names.index("Estados Unidos")
        self.add_item(CountrySelect("🌎 Latinoamérica", names[:split]))
        self.add_item(CountrySelect("🌍 Resto del mundo", names[split:]))

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True
        if self.message:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass  # the message was deleted


@commands.command(name="ayuda")
async def help_menu(ctx):
    """Muestra el menú en español"""
    await ctx.send(HELP)


@commands.command(name="hora")
async def local_time(ctx, *, country=None):
    """Hora local de un país"""
    if country is None:
        view = CountryView()
        view.message = await ctx.send("🕒 Elige un país:", view=view)
        return
    await ctx.send(time_message(country))


@commands.command(name="comida")
async def food_info(ctx, *, animal=None):
    """Alimentos aptos y peligrosos para un animal"""
    if animal is None:
        await ctx.send("🍽️ **Animales disponibles:** " + ", ".join(FOODS)
                       + "\nEscribe, por ejemplo: `$comida perro`")
        return
    await ctx.send(food_message(animal))


@commands.command(name="paises")
async def country_list(ctx):
    """Países disponibles para $hora"""
    await ctx.send("🌎 **Países disponibles:** " + ", ".join(COUNTRIES))


@commands.command(name="servidor")
async def server_info(ctx):
    """Datos del servidor"""
    guild = ctx.guild
    if guild is None:
        await ctx.send("Este comando solo funciona dentro de un servidor.")
        return
    await ctx.send(
        f"🏠 **Servidor:** {guild.name}\n"
        f"👥 **Miembros:** {guild.member_count}\n"
        f"💬 **Canales de texto:** {len(guild.text_channels)}\n"
        f"🔊 **Canales de voz:** {len(guild.voice_channels)}\n"
        f"🏷️ **Roles:** {len(guild.roles) - 1}\n"  # without @everyone

        f"👑 **Dueño:** <@{guild.owner_id}>\n"
        f"📅 **Creado el:** {guild.created_at:%d/%m/%Y}",
        # Show names without notifying anyone
        allowed_mentions=discord.AllowedMentions.none(),
    )


@commands.command(name="usuario")
async def user_info(ctx):
    """Datos de quien escribe"""
    user = ctx.author
    text = (f"🙋 **Usuario:** {user.display_name}\n"
            f"📅 **Cuenta creada:** {user.created_at:%d/%m/%Y}")
    joined = getattr(user, "joined_at", None)
    if joined:
        text += f"\n🚪 **Entró al servidor:** {joined:%d/%m/%Y}"
    await ctx.send(text, allowed_mentions=discord.AllowedMentions.none())


@commands.command(name="dato")
async def fact(ctx):
    """Dato curioso"""
    await ctx.send("💡 " + random.choice(FACTS))


@commands.command(name="idea")
async def idea(ctx):
    """Una idea para hacer"""
    await ctx.send("✨ " + random.choice(IDEAS))


@commands.command(name="reto")
async def challenge(ctx):
    """Un reto"""
    await ctx.send("🎯 **Tu reto:** " + random.choice(CHALLENGES))


@commands.command(name="chiste")
async def joke(ctx):
    """Un chiste"""
    await ctx.send("😄 " + random.choice(JOKES))


@commands.command(name="consejo")
async def tip(ctx):
    """Un consejo útil"""
    await ctx.send("📝 " + random.choice(TIPS))


@commands.command(name="dado")
async def dice(ctx):
    """Lanza un dado"""
    await ctx.send(f"🎲 Salió el **{random.randint(1, 6)}**")


@commands.command(name="moneda")
async def coin(ctx):
    """Lanza una moneda"""
    await ctx.send(f"🪙 Salió **{random.choice(['cara', 'cruz'])}**")


ALL_COMMANDS = [help_menu, local_time, country_list, server_info, user_info, fact, idea,
                challenge, joke, tip, dice, coin, food_info]


def setup_commands(bot):
    for command in ALL_COMMANDS:
        bot.add_command(command)
