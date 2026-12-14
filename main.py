import discord
from discord.ext import commands
import random, json, os, time
from datetime import datetime

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

ARQUIVO = "dados.json"

def carregar():
    if os.path.exists(ARQUIVO):
        with open(ARQUIVO, "r") as f:
            return json.load(f)
    return {"coins": {}, "inventario": {}, "daily": {}}

def salvar():
    with open(ARQUIVO, "w") as f:
        json.dump(dados, f)

dados = carregar()
coins = {int(k): v for k, v in dados.get("coins", {}).items()}
inventario = {int(k): v for k, v in dados.get("inventario", {}).items()}
ultimo_daily = {int(k): v for k, v in dados.get("daily", {}).items()}

def sync_salvar():
    dados["coins"] = {str(k): v for k, v in coins.items()}
    dados["inventario"] = {str(k): v for k, v in inventario.items()}
    dados["daily"] = {str(k): v for k, v in ultimo_daily.items()}
    salvar()

LOJA = {
    "vip": {"preco": 1000, "nome": "Cargo VIP 👑"},
    "titulo": {"preco": 500, "nome": "Título Lendário ⭐"},
    "meme": {"preco": 200, "nome": "Meme Exclusivo 😂"},
}

def embed(titulo, desc, cor=0x8B00FF):
    e = discord.Embed(title=titulo, description=desc, color=cor)
    e.set_footer(text="ZYNX • Sistema Profissional")
    e.timestamp = datetime.now()
    return e

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"ZYNX online como {bot.user} | PROFISSIONAL ATIVO")

@bot.event
async def on_member_join(member):
    canal = discord.utils.get(member.guild.text_channels, name="geral")
    if canal:
        e = embed("👋 Novo membro!", f"Bem-vindo(a) {member.mention} ao servidor!\nDigita `/ajuda` pra ver os comandos do ZYNX.", 0x00FF00)
        e.set_thumbnail(url=member.display_avatar.url)
        await canal.send(embed=e)

@bot.tree.command(name="ajuda", description="Ver todos os comandos do ZYNX")
async def ajuda(interaction: discord.Interaction):
    e = embed("🤖 ZYNX - Painel de Comandos", "**💰 Economia**\n`/daily` - Prêmio diário (1x por dia)\n`/coins` - Ver saldo\n`/ranking` - Top 5 mais ricos\n`/perfil` - Seu perfil\n\n**🎰 Jogos**\n`/roleta` - Apostar na roleta\n`/slots` - Caça-níquel\n`/caraoucoroa` - Cara ou coroa\n\n**🛒 Loja**\n`/loja` - Ver loja\n`/comprar` - Comprar item\n\n**😂 Diversão**\n`/meme` - Meme aleatório\n`/8ball` - Pergunte ao ZYNX", 0x8B00FF)
    await interaction.response.send_message(embed=e)

@bot.tree.command(name="daily", description="Pegar seu prêmio diário")
async def daily(interaction: discord.Interaction):
    user = interaction.user.id
    agora = time.time()
    ultimo = ultimo_daily.get(user, 0)
    if agora - ultimo < 86400:
        falta = int((86400 - (agora - ultimo)) // 3600)
        await interaction.response.send_message(embed=embed("⏳ Daily já resgatado", f"Volta em **{falta}h** pra pegar de novo!", 0xFF0000))
        return
    ganho = random.randint(30, 80)
    coins[user] = coins.get(user, 0) + ganho
    ultimo_daily[user] = agora
    sync_salvar()
    await interaction.response.send_message(embed=embed("💰 Daily Resgatado!", f"Tu ganhou **{ganho} coins**!\nSaldo atual: **{coins[user]} coins**", 0x00FF00))

@bot.tree.command(name="coins", description="Ver seus coins")
async def coins_cmd(interaction: discord.Interaction):
    total = coins.get(interaction.user.id, 0)
    await interaction.response.send_message(embed=embed("💰 Sua Carteira", f"{interaction.user.mention}\nSaldo: **{total} coins**"))

@bot.tree.command(name="ranking", description="Ver o ranking de coins")
async def ranking(interaction: discord.Interaction):
    if not coins:
        await interaction.response.send_message(embed=embed("🏆 Ranking", "Ninguém tem coins ainda! Usa /daily"))
        return
    top = sorted(coins.items(), key=lambda x: x[1], reverse=True)[:5]
    texto = ""
    medalhas = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
    for i, (uid, valor) in enumerate(top):
        texto += f"{medalhas[i]} <@{uid}> — **{valor} coins**\n"
    await interaction.response.send_message(embed=embed("🏆 RANKING ZYNX", texto, 0xFFD700))

@bot.tree.command(name="perfil", description="Ver seu perfil")
async def perfil(interaction: discord.Interaction):
    total = coins.get(interaction.user.id, 0)
    meus = inventario.get(interaction.user.id, [])
    itens = ", ".join(meus) if meus else "Nenhum"
    e = embed(f"👤 Perfil de {interaction.user.name}", f"💰 Coins: **{total}**\n⭐ Nível: **{total // 200 + 1}**\n🎒 Itens: {itens}")
    e.set_thumbnail(url=interaction.user.display_avatar.url)
    await interaction.response.send_message(embed=e)

@bot.tree.command(name="meme", description="Meme aleatório")
async def meme(interaction: discord.Interaction):
    memes = ["Quando o professor fala que vai ter prova surpresa", "Eu esperando o daily do ZYNX", "Quando tu tem 1 coin e o amigo tem 10 mil", "Eu no ranking em último"]
    await interaction.response.send_message(embed=embed("😂 Meme do ZYNX", random.choice(memes)))

@bot.tree.command(name="roleta", description="Apostar coins na roleta")
async def roleta(interaction: discord.Interaction, valor: int, cor: str):
    user = interaction.user.id
    saldo = coins.get(user, 0)
    if valor <= 0 or saldo < valor:
        await interaction.response.send_message(embed=embed("❌ Erro", f"Tu tem {saldo} coins. Aposta inválida.", 0xFF0000))
        return
    cor = cor.lower()
    if cor not in ["vermelho", "preto", "verde"]:
        await interaction.response.send_message(embed=embed("❌ Erro", "Escolhe: vermelho, preto ou verde", 0xFF0000))
        return
    resultado = random.choices(["vermelho", "preto", "verde"], weights=[48, 48, 4])[0]
    if resultado == cor:
        premio = valor * 14 if cor == "verde" else valor * 2
        coins[user] = saldo + premio
        sync_salvar()
        await interaction.response.send_message(embed=embed("🎰 TU GANHOU!", f"Caiu **{resultado}**!\n+{premio} coins\nSaldo: {coins[user]}", 0x00FF00))
    else:
        coins[user] = saldo - valor
        sync_salvar()
        await interaction.response.send_message(embed=embed("🎰 Tu perdeu...", f"Caiu **{resultado}**\n-{valor} coins\nSaldo: {coins[user]}", 0xFF0000))

@bot.tree.command(name="slots", description="Jogar no caça-níquel")
async def slots(interaction: discord.Interaction, valor: int):
    user = interaction.user.id
    saldo = coins.get(user, 0)
    if valor <= 0 or saldo < valor:
        await interaction.response.send_message(embed=embed("❌ Erro", f"Tu tem {saldo} coins.", 0xFF0000))
        return
    simbolos = ["🍒", "🍋", "🔔", "💎", "7️⃣"]
    r = [random.choice(simbolos) for _ in range(3)]
    resultado = " | ".join(r)
    if r[0] == r[1] == r[2]:
        premio = valor * 5
        coins[user] = saldo + premio
        sync_salvar()
        await interaction.response.send_message(embed=embed("🎰 JACKPOT!", f"{resultado}\nTu ganhou **{premio}** coins! Saldo: {coins[user]}", 0xFFD700))
    elif r[0] == r[1] or r[1] == r[2] or r[0] == r[2]:
        premio = valor
        coins[user] = saldo + premio
        sync_salvar()
        await interaction.response.send_message(embed=embed("🎰 Quase!", f"{resultado}\nTu ganhou **{premio}** coins! Saldo: {coins[user]}", 0x00FF00))
    else:
        coins[user] = saldo - valor
        sync_salvar()
        await interaction.response.send_message(embed=embed("🎰 Perdeu", f"{resultado}\n-{valor} coins. Saldo: {coins[user]}", 0xFF0000))

@bot.tree.command(name="caraoucoroa", description="Apostar cara ou coroa")
async def caraoucoroa(interaction: discord.Interaction, valor: int, escolha: str):
    user = interaction.user.id
    saldo = coins.get(user, 0)
    if valor <= 0 or saldo < valor:
        await interaction.response.send_message(embed=embed("❌ Erro", f"Tu tem {saldo} coins.", 0xFF0000))
        return
    escolha = escolha.lower()
    if escolha not in ["cara", "coroa"]:
        await interaction.response.send_message(embed=embed("❌ Erro", "Escolhe cara ou coroa", 0xFF0000))
        return
    resultado = random.choice(["cara", "coroa"])
    if resultado == escolha:
        coins[user] = saldo + valor
        sync_salvar()
        await interaction.response.send_message(embed=embed("🪙 Ganhou!", f"Caiu **{resultado}**! +{valor} coins. Saldo: {coins[user]}", 0x00FF00))
    else:
        coins[user] = saldo - valor
        sync_salvar()
        await interaction.response.send_message(embed=embed("🪙 Perdeu", f"Caiu **{resultado}**. -{valor} coins. Saldo: {coins[user]}", 0xFF0000))

@bot.tree.command(name="8ball", description="Pergunte algo ao ZYNX")
async def ball8(interaction: discord.Interaction, pergunta: str):
    respostas = ["Sim, com certeza! ✅", "Não, nem pensar ❌", "Talvez... 🤔", "Com certeza absoluta! 🔥", "Melhor não... 😅", "Pergunta de novo mais tarde", "Os sinais dizem que sim!"]
    await interaction.response.send_message(embed=embed("🎱 ZYNX Responde", f"**Pergunta:** {pergunta}\n**Resposta:** {random.choice(respostas)}"))

@bot.tree.command(name="loja", description="Ver a loja do ZYNX")
async def loja(interaction: discord.Interaction):
    texto = ""
    for chave, item in LOJA.items():
        texto += f"`{chave}` - {item['nome']} - **{item['preco']} coins**\n"
    texto += "\nPra comprar: `/comprar item:vip`"
    await interaction.response.send_message(embed=embed("🛒 LOJA ZYNX", texto))

@bot.tree.command(name="comprar", description="Comprar item da loja")
async def comprar(interaction: discord.Interaction, item: str):
    user = interaction.user.id
    item = item.lower()
    if item not in LOJA:
        await interaction.response.send_message(embed=embed("❌ Erro", "Item não existe! Vê a /loja", 0xFF0000))
        return
    preco = LOJA[item]["preco"]
    saldo = coins.get(user, 0)
    if saldo < preco:
        await interaction.response.send_message(embed=embed("❌ Saldo insuficiente", f"Tu tem {saldo}, precisa de {preco}", 0xFF0000))
        return
    coins[user] = saldo - preco
    inventario.setdefault(user, []).append(LOJA[item]["nome"])
    sync_salvar()
    await interaction.response.send_message(embed=embed("✅ Compra feita!", f"Tu comprou **{LOJA[item]['nome']}** por {preco} coins!\nSobrou: {coins[user]}", 0x00FF00))

bot.run(os.getenv("TOKEN"))