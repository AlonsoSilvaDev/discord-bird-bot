import asyncio
import logging
import os
import sqlite3
import tempfile

import discord
from discord.ext import commands
from PIL import UnidentifiedImageError
import requests

from bird_info import build_reply
from diary import hash_file, record_sighting, setup_diary
from extras import setup_commands
from model import get_class

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='$', intents=intents)
setup_commands(bot)
setup_diary(bot)

@bot.event
async def on_ready():
    print(f'We have logged in as {bot.user}')

def get_json(url):
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    return res.json()

def get_duck_image_url():
    return get_json('https://random-d.uk/api/random')['url']

def get_dog_image_url():
    return get_json('https://dog.ceo/api/breeds/image/random')['message']

def get_cat_image_url():
    return get_json('https://api.thecatapi.com/v1/images/search')[0]['url']

def get_fox_image_url():
    return get_json('https://randomfox.ca/floof/')['image']


async def send_animal_image(ctx, animal, get_image_url):
    try:
        # Run in a thread so the bot keeps responding while it waits
        image_url = await asyncio.to_thread(get_image_url)
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError):
        logging.exception('%s request failed', animal)
        await ctx.send(f"Sorry, I could not get a {animal} right now :(")
        return
    await ctx.send(image_url)


@bot.command('duck')
async def duck(ctx):
    '''The duck command returns the photo of the duck'''
    await send_animal_image(ctx, 'duck', get_duck_image_url)


@bot.command('dog')
async def dog(ctx):
    '''The dog command returns the photo of a dog'''
    await send_animal_image(ctx, 'dog', get_dog_image_url)


@bot.command('cat')
async def cat(ctx):
    '''The cat command returns the photo of a cat'''
    await send_animal_image(ctx, 'cat', get_cat_image_url)


@bot.command('fox')
async def fox(ctx):
    '''The fox command returns the photo of a fox'''
    await send_animal_image(ctx, 'fox', get_fox_image_url)


@bot.command()
async def check(ctx):
    if not ctx.message.attachments:
        await ctx.send("Te faltó adjuntar la imagen :(")
        return

    for attachment in ctx.message.attachments:
        try:
            # Never use the uploaded file name as a path: it could overwrite project files
            with tempfile.TemporaryDirectory() as folder:
                image_path = os.path.join(folder, "upload")
                await attachment.save(image_path)
                photo_hash = hash_file(image_path)
                class_name, confidence = await asyncio.to_thread(
                    get_class,
                    model_path="./keras_model.h5",
                    labels_path="labels.txt",
                    image_path=image_path,
                )
        except UnidentifiedImageError:
            await ctx.send(f"{attachment.filename} no es una imagen válida :(")
        except Exception:
            logging.exception('Image check failed')
            await ctx.send(f"No pude analizar {attachment.filename} :(")
        else:
            reply = build_reply(class_name, confidence)
            try:
                guild_id = ctx.guild.id if ctx.guild else 0
                points = record_sighting(guild_id, ctx.author.id, class_name, confidence, photo_hash)
            except sqlite3.Error:
                logging.exception('Could not save the sighting')
                points = "⚠️ No pude guardar tus puntos."
            if points:
                reply += "\n" + points
            await ctx.send(reply)


if __name__ == '__main__':
    # The token is secret: it is read from the environment (pipenv loads the .env file)
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        raise SystemExit('Falta el token: escríbelo en el archivo .env como DISCORD_TOKEN=...')
    bot.run(token)
