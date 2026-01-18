import os
import json
import discord

# ================= CONFIG =================
# IDs dos servidores de emojis
EMOJI_GUILDS = [
    1462289599870144705,  # frutas
    1462289084687974537,  # perms
    1462289344542015611,  # skins
    1462291826307236024,  # gamepass
]

TOKEN = os.getenv("DISCORD_TOKEN")  # token vem do ambiente
if not TOKEN:
    raise RuntimeError("Defina a variável de ambiente DISCORD_TOKEN com o token do bot.")

# ================= BOT =================
intents = discord.Intents.default()
intents.guilds = True

class ScanBot(discord.Client):
    async def on_ready(self):
        print(f"✅ Logado como {self.user} ({self.user.id})")

        emoji_map = {}      # nome -> "<:nome:id>"
        lines = []          # dump detalhado
        duplicates = {}    # nomes duplicados

        for gid in EMOJI_GUILDS:
            guild = self.get_guild(gid)
            if not guild:
                print(f"⚠️ Não achei o servidor {gid}. O bot está nele?")
                continue

            print(f"📌 Servidor: {guild.name} ({guild.id}) | Emojis: {len(guild.emojis)}")
            for e in guild.emojis:
                name = e.name.lower()
                s = str(e)  # "<:nome:id>"
                lines.append(f"{guild.id}\t{guild.name}\t{name}\t{s}")

                if name in emoji_map and emoji_map[name] != s:
                    duplicates.setdefault(name, [emoji_map[name]])
                    duplicates[name].append(s)
                else:
                    emoji_map[name] = s

        # Salva arquivos
        with open("emoji_map.json", "w", encoding="utf-8") as f:
            json.dump(emoji_map, f, ensure_ascii=False, indent=2)

        with open("emoji_names.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(sorted(emoji_map.keys())))

        with open("emoji_dump.tsv", "w", encoding="utf-8") as f:
            f.write("guild_id\tguild_name\temoji_name\temoji_str\n")
            f.write("\n".join(lines))

        if duplicates:
            with open("emoji_duplicates.json", "w", encoding="utf-8") as f:
                json.dump(duplicates, f, ensure_ascii=False, indent=2)
            print(f"⚠️ Nomes duplicados: {len(duplicates)} (salvo em emoji_duplicates.json)")

        print(f"✅ Concluído! Emojis únicos: {len(emoji_map)}")
        await self.close()

client = ScanBot(intents=intents)
client.run(TOKEN)
