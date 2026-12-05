"""Bird diary: points, personal collection and server ranking, stored in SQLite."""
import hashlib
import os
import sqlite3
from contextlib import closing

import discord
from discord.ext import commands

from bird_info import BIRDS, MIN_CONFIDENCE

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "diary.db")
POINTS = 10
PLURALS = {"Sparrow": "Gorriones", "Pigeon": "Palomas"}


def connect():
    connection = sqlite3.connect(DB_PATH)
    # The same photo can only count once in each server
    connection.execute("""CREATE TABLE IF NOT EXISTS sightings (
        guild_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        bird TEXT NOT NULL,
        photo_hash TEXT NOT NULL,
        UNIQUE (guild_id, photo_hash))""")
    return connection


def hash_file(path):
    """Fingerprint of a file, to recognise a photo that was already sent."""
    with open(path, "rb") as file:
        return hashlib.sha256(file.read()).hexdigest()


def record_sighting(guild_id, user_id, bird, confidence, photo_hash):
    """Save the sighting and return the line to add to the reply, or None."""
    if confidence < MIN_CONFIDENCE or bird not in BIRDS:
        return None
    with closing(connect()) as connection, connection:
        saved = connection.execute(
            "INSERT OR IGNORE INTO sightings VALUES (?, ?, ?, ?)",
            (guild_id, user_id, bird, photo_hash)).rowcount
        total = connection.execute(
            "SELECT COUNT(*) FROM sightings WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id)).fetchone()[0] * POINTS
    if not saved:
        return "📷 Esta foto ya estaba registrada, no suma puntos."
    return f"⭐ **+{POINTS} puntos** (llevas {total}). Mira tu diario con `$micoleccion`"


def collection_message(guild_id, user_id):
    with closing(connect()) as connection:
        counts = dict(connection.execute(
            "SELECT bird, COUNT(*) FROM sightings WHERE guild_id = ? AND user_id = ? GROUP BY bird",
            (guild_id, user_id)).fetchall())
    if not counts:
        return "📔 Tu diario está vacío. Sube la foto de un ave con `$check`."
    lines = ["📔 **Tu diario de aves**"]
    lines += [f"{PLURALS[bird]}: **{counts.get(bird, 0)}**" for bird in PLURALS]
    lines.append(f"⭐ Total: **{sum(counts.values()) * POINTS} puntos**")
    return "\n".join(lines)


def ranking_message(guild_id):
    with closing(connect()) as connection:
        rows = connection.execute(
            "SELECT user_id, COUNT(*) AS total FROM sightings WHERE guild_id = ? "
            "GROUP BY user_id ORDER BY total DESC, user_id LIMIT 10",
            (guild_id,)).fetchall()
    if not rows:
        return "🏆 Todavía no hay puntos. Sé la primera persona en usar `$check`."
    lines = ["🏆 **Ranking de observadores de aves**"]
    lines += [f"{place}. <@{user_id}> — {total * POINTS} puntos"
              for place, (user_id, total) in enumerate(rows, start=1)]
    return "\n".join(lines)


@commands.command(name="micoleccion")
async def my_collection(ctx):
    """Tus avistamientos y puntos"""
    guild_id = ctx.guild.id if ctx.guild else 0
    await ctx.send(collection_message(guild_id, ctx.author.id))


@commands.command(name="ranking")
async def ranking(ctx):
    """Los mejores observadores del servidor"""
    if ctx.guild is None:
        await ctx.send("Este comando solo funciona dentro de un servidor.")
        return
    # Show names without notifying anyone
    await ctx.send(ranking_message(ctx.guild.id), allowed_mentions=discord.AllowedMentions.none())


def setup_diary(bot):
    bot.add_command(my_collection)
    bot.add_command(ranking)
