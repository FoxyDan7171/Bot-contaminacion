import os
import requests
import discord
from discord.ext import commands
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
API_KEY = os.getenv("OPENWEATHER_API_KEY")

print("TOKEN:", TOKEN)
print("API_KEY:", API_KEY)


# Verificar que existan las variables


if API_KEY is None:
    raise ValueError("No se encontró OPENWEATHER_API_KEY en el archivo .env")

# Configurar intents
intents = discord.Intents.default()
intents.message_content = True

# Crear bot
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"✅ Bot conectado como {bot.user}")

@bot.command()
async def contaminacion(ctx, *, lugar: str):
    """
    Ejemplo:
    !contaminacion San José
    !contaminacion Limón
    !contaminacion Cartago
    """

    try:
        # Buscar las coordenadas del lugar
        geo_url = (
            f"http://api.openweathermap.org/geo/1.0/direct"
            f"?q={lugar},CR&limit=1&appid={API_KEY}"
        )

        geo_respuesta = requests.get(geo_url, timeout=10)
        geo_respuesta.raise_for_status()

        geo_datos = geo_respuesta.json()

        if len(geo_datos) == 0:
            await ctx.send("❌ No encontré ese lugar en Costa Rica.")
            return

        lat = geo_datos[0]["lat"]
        lon = geo_datos[0]["lon"]
        nombre = geo_datos[0]["name"]

        # Buscar la contaminación usando las coordenadas
        url = (
            f"https://api.openweathermap.org/data/2.5/air_pollution"
            f"?lat={lat}&lon={lon}&appid={API_KEY}"
        )

        respuesta = requests.get(url, timeout=10)
        respuesta.raise_for_status()

        datos = respuesta.json()

        aqi = datos["list"][0]["main"]["aqi"]
        componentes = datos["list"][0]["components"]

        niveles = {
            1: "🟢 Buena",
            2: "🟡 Aceptable",
            3: "🟠 Moderada",
            4: "🔴 Mala",
            5: "🟣 Muy mala"
        }

        mensaje = (
            f"📍 **Lugar:** {nombre}, Costa Rica\n\n"
            f"🌍 **Calidad del aire**\n\n"
            f"**AQI:** {aqi} - {niveles.get(aqi, 'Desconocido')}\n\n"
            f"🌫️ PM2.5: {componentes['pm2_5']} µg/m³\n"
            f"🌫️ PM10: {componentes['pm10']} µg/m³\n"
            f"🟤 CO: {componentes['co']} µg/m³\n"
            f"🟠 NO₂: {componentes['no2']} µg/m³\n"
            f"🔵 O₃: {componentes['o3']} µg/m³"
        )

        await ctx.send(mensaje)

    except requests.exceptions.RequestException:
        await ctx.send("❌ Error al conectar con OpenWeather.")

    except Exception as e:
        await ctx.send(f"❌ Ocurrió un error: {e}")
# Ejecutar el bot
bot.run(TOKEN)