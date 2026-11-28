import os
import discord
from discord import app_commands
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

ai_client = genai.Client(api_key=GEMINI_API_KEY)

class SearchBot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()

client = SearchBot()

@client.event
async def on_ready():
    print(f"Bot online sebagai {client.user}")

@client.tree.command(name="search", description="Cari info di Google lewat Gemini")
async def search(interaction: discord.Interaction, query: str):
    await interaction.response.defer()
    try:
        response = ai_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=query,
            config=types.GenerateContentConfig(
                tools=[{"google_search": {}}],
            ),
        )
        answer = response.text or "Tidak ada hasil."
        embed = discord.Embed(title=f"Hasil: {query}", description=answer[:3800], color=discord.Color.blue())
        await interaction.followup.send(embed=embed)
    except Exception as e:
        await interaction.followup.send(f"Error: {e}")

client.run(DISCORD_TOKEN)
