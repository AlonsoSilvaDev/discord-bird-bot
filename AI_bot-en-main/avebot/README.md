# 🐦 AveBot

Bot de Discord que reconoce gorriones y palomas en fotos, indica qué alimentos son aptos para distintos animales y premia los avistamientos con puntos.

## Problema que atiende

Muchas personas alimentan a los animales sin saber qué les hace daño. AveBot entrega esa información y motiva a observar aves.

## Cómo funciona

1. La persona sube una foto con `$check`.
2. Un modelo de Keras (`keras_model.h5`) estima si es un gorrión o una paloma.
3. Con menos de 70% de confianza, el bot pide otra foto y no da puntos.
4. Con 70% o más, explica qué darle, qué evitar y cómo ayudar.
5. Suma 10 puntos y guarda el avistamiento en una base SQLite (`diary.db`).

## Comandos

| Comando | Qué hace |
|---|---|
| `$check` + foto | Reconoce el ave, da consejos y suma puntos |
| `$micoleccion` | Muestra tus avistamientos y puntos |
| `$ranking` | Muestra los 10 con más puntos del servidor |
| `$comida perro` | Alimentos aptos y peligrosos (perro, gato, conejo, hámster, gorrión, paloma) |
| `$hora` | Hora de un país, elegido en un menú o escrito (`$hora chile`) |
| `$paises` | Países disponibles |
| `$dato` `$consejo` | Dato curioso o consejo útil |
| `$idea` `$reto` `$chiste` | Ideas, retos y chistes |
| `$dado` `$moneda` | Lanza un dado o una moneda |
| `$duck` `$dog` `$cat` `$fox` | Fotos de animales |
| `$servidor` `$usuario` | Datos del servidor o tuyos |
| `$ayuda` | Menú de ayuda |

## Instalación

Necesitas Python 3.11. Los comandos son para Windows (PowerShell).

1. Instala pipenv:

   ```powershell
   py -3.11 -m pip install pipenv
   ```

2. Instala las dependencias:

   ```powershell
   py -3.11 -m pipenv install
   ```

3. Crea tu bot en el [Discord Developer Portal](https://discord.com/developers/applications), activa **Message Content Intent** e invítalo a tu servidor.

4. Crea un archivo `.env` en la carpeta del proyecto:

   ```
   DISCORD_TOKEN=tu_token
   ```

5. Inicia el bot:

   ```powershell
   py -3.11 -m pipenv run python main.py
   ```

> ⚠️ Nunca subas ni compartas tu archivo `.env`: con el token, cualquiera puede controlar tu bot.

## Entrenar el modelo

1. Copia al menos 20 fotos (idealmente 80 o más) en cada carpeta: `fotos/Sparrow`, `fotos/Pigeon` y `fotos/NoBird` (imágenes sin esas aves).
2. Ejecuta:

   ```powershell
   py -3.11 -m pipenv run python train.py
   ```

3. Reinicia el bot. El modelo anterior queda guardado en la carpeta `backup`.

## Archivos

| Archivo | Contenido |
|---|---|
| `main.py` | Inicio del bot, `$check` y fotos de animales |
| `model.py` | Carga y uso del modelo |
| `train.py` | Entrenamiento del modelo en tu computador |
| `bird_info.py` | Consejos sobre cada ave |
| `food_info.py` | Alimentos por animal |
| `diary.py` | Puntos, colección y ranking |
| `extras.py` | Hora, información y diversión |
| `keras_model.h5`, `labels.txt` | Modelo entrenado y sus etiquetas |

## Limitaciones

- Solo reconoce gorriones y palomas.
- Puede confundirse con imágenes sin aves y darles puntos. Se podría mejorar entrenando una clase "no es un ave".
- Una foto recortada o guardada de nuevo cuenta como distinta.
- La información sobre alimentos es orientativa y no reemplaza a un veterinario.

## Mejoras futuras

- Reconocer más especies de aves.
- Retos diarios y rachas.
- Recordatorios.
