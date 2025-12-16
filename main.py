import os
import json
import random
import threading
import discord
import datetime
from discord.ext import commands
from discord.ext import tasks
from flask import Flask
WEATHER_API_KEY = "7d12c5bcb1245794489bf75f39046185"
WEATHER_URL = "http://api.openweathermap.org/data/2.5/weather"
GELISTIRICI_ID = 833635722241769482

import requests
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot çalışıyor!"

def run_flask():
    app.run(host='0.0.0.0', port=5000)

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.presences = True

bot = commands.Bot(command_prefix='!', intents=intents)

AYAR_DOSYASI = "ayarlar.json"

def kanal_kaydet(id):
    veri = {"indirim_kanali": id}
    with open(AYAR_DOSYASI, "w") as f:
        json.dump(veri, f)

def kanal_yukle():
    if os.path.exists(AYAR_DOSYASI):
        with open(AYAR_DOSYASI, "r") as f:
            try:
                veri = json.load(f)
                return veri.get("indirim_kanali")
            except json.JSONDecodeError:
                return None
    return None

@bot.event
async def on_ready():
    await bot.change_presence(activity=discord.Game(name="Benim için !yardım yaz:)"))
    print(f'Bot başarıyla giriş yaptı: {bot.user}')

    if not otomatik_indirim.is_running():
        otomatik_indirim.start()

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    content = message.content.lower()
    
    if any(word in content for word in ["teddy", "ayıcık", "ayı"]):
        try:
            await message.add_reaction('🐻')
        except Exception as e:
            print(f"Hata: Emoji eklenirken bir sorun oluştu: {e}")
            
    await bot.process_commands(message)

class RaporModal(discord.ui.Modal, title="Hata / Geri Bildirim Raporu"):
    def __init__(self, bot):
        super().__init__()
        self.bot = bot

    rapor_metni = discord.ui.TextInput(
        label="Hata Raporu / Geri Bildiriminizi Buraya Yazın",
        style=discord.TextStyle.paragraph,
        placeholder="Örn: !hava komutu şehir adını tanımıyor veya Yeni !takvim komutu ekleyelim.",
        max_length=500,
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        gelistirici = self.bot.get_user(GELISTIRICI_ID)
        rapor_eden = interaction.user
        
        await interaction.response.send_message("✅ Raporunuz başarıyla geliştiriciye iletildi! Teşekkür ederiz.", ephemeral=True)

        if gelistirici:
            embed = discord.Embed(
                title="🚨 Yeni Hata/Geri Bildirim Raporu",
                description=self.rapor_metni.value,
                color=discord.Color.red()
            )
            embed.add_field(name="Rapor Eden", value=f"{rapor_eden.mention} (`{rapor_eden.id}`)", inline=False)
            embed.set_footer(text=f"Sunucu: {interaction.guild.name} | Zaman: {datetime.datetime.now().strftime('%H:%M:%S')}")
            
            try:
                # DM'i geliştiriciye gönder
                await gelistirici.send(embed=embed)
            except Exception as e:
                print(f"HATA: Geliştiriciye DM gönderilemedi: {e}")
        else:
            print("HATA: Geliştirici ID'si bulunamadı veya yanlış.")


class DestekView(discord.ui.View):
    def __init__(self, bot):
        super().__init__(timeout=300) 
        self.bot = bot
        
    @discord.ui.button(label="📢 Hata / Fikir Raporu Gönder", style=discord.ButtonStyle.red)
    async def rapor_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(RaporModal(self.bot))

@bot.command()
async def zar(ctx, maks_sayi: int = None):
    if maks_sayi is None or maks_sayi < 1:
        await ctx.send("Lütfen geçerli bir maksimum sayı belirt! Örnek: `!zar 6`")
        return
    sonuc = random.randint(1, maks_sayi)
    await ctx.send(f"🎲 Zar atıldı: **{sonuc}** (1-{maks_sayi})")

@bot.command(name='istatistik', aliases=['info', 'durum'])
async def bot_istatistik(ctx):
    gecikme = round(bot.latency * 1000)
    
    sunucu_sayisi = len(bot.guilds)
    
    toplam_kullanici = sum(g.member_count for g in bot.guilds)
    
    embed = discord.Embed(
        title="🧸 Ayıcık Bot İstatistikleri",
        color=0x8E44AD # Mor renk
    )
    
    embed.set_thumbnail(url=bot.user.display_avatar.url)
    
    embed.add_field(name="Ping (Gecikme)", value=f"{gecikme}ms", inline=True)
    embed.add_field(name="Toplam Sunucu", value=sunucu_sayisi, inline=True)
    embed.add_field(name="Toplam Kullanıcı", value=toplam_kullanici, inline=True)
    
    simdiki_zaman = datetime.datetime.now().strftime('%d/%m/%Y %H:%M')
    embed.set_footer(text=f"Geliştirici: tinerci_teddy | {simdiki_zaman}")
    
    await ctx.send(embed=embed)

@bot.command(name='seçenek')
async def secim(ctx, *secenekler):  
    
    secenek_listesi = list(secenekler)
    
    if len(secenek_listesi) < 2:
        await ctx.send("Lütfen en az iki seçenek belirtin ve onları sadece **boşlukla** ayırın. Örnek: `!seçenek çay kahve su`")
        return

    sayi_emojileri = ['1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣', '6️⃣', '7️⃣', '8️⃣', '9️⃣', '🔟']

    rastgele_secim = random.choice(secenek_listesi)
    
    liste_metni = ""
    max_secenek = min(len(secenek_listesi), 10)
    
    for i in range(max_secenek):
        liste_metni += f"{sayi_emojileri[i]} {secenek_listesi[i]}\n"

    embed = discord.Embed(
        title="🤔 Karar Veriliyor ve Oylanıyor!",
        description="Aşağıdaki seçeneklerden birine tıklayarak oyunuzu kullanabilir veya botun rastgele kararını bekleyebilirsiniz:",
        color=0x2ECC71
    )
    
    embed.add_field(
        name="Sunulan Seçenekler:",
        value=liste_metni,
        inline=False
    )
    
    embed.set_footer(text=f"Botun Kararı: {rastgele_secim}")
    
    gonderilen_mesaj = await ctx.send(embed=embed) # Gönderilen mesajı yakalamamız gerekiyor
    
    for i in range(max_secenek):
        await gonderilen_mesaj.add_reaction(sayi_emojileri[i])

@bot.command()
async def ping(ctx):
    latency = round(bot.latency * 1000)
    await ctx.send(f"Gecikme: **{latency}ms**")

@bot.command(name='destek', aliases=['feedback', 'rapor'])
async def destek_komutu(ctx):
    embed = discord.Embed(
        title="Yardım ve Geri Bildirim Merkezi",
        description="Bot ile ilgili bir hata mı buldunuz ya da bir öneriniz mi var? Aşağıdaki butona tıklayarak geliştiriciye kolayca özel mesaj gönderebilirsiniz!",
        color=discord.Color.blue()
    )
    
    # Mesajı buton ile birlikte gönder
    await ctx.send(embed=embed, view=DestekView(bot=ctx.bot))

@bot.command(name='kimdir')
async def kimdir(ctx, member: discord.Member = None):
    if member is None:
        member = ctx.author

    discord_katilma = member.created_at.strftime("%d %B %Y, %H:%M")
    sunucuya_katilma = member.joined_at.strftime("%d %B %Y, %H:%M")
    
    roller = [role.name for role in member.roles if role.name != '@everyone']
    roller_listesi = ", ".join(roller) if roller else "Yok"

    embed = discord.Embed(
        title=f"👤 {member.display_name} Hakkında Bilgiler",
        color=member.color if member.color != discord.Color.default() else 0x3498DB # Mavi
    )
    
    embed.set_thumbnail(url=member.avatar.url)
    
    embed.add_field(name="Kullanıcı Adı", value=member.name, inline=True)
    embed.add_field(name="ID", value=member.id, inline=True)
    embed.add_field(name="Durum", value=str(member.status).capitalize(), inline=True)
    
    embed.add_field(name="Discord'a Katıldı", value=discord_katilma, inline=False)
    embed.add_field(name="Sunucuya Katıldı", value=sunucuya_katilma, inline=False)
    
    embed.add_field(name=f"Roller ({len(roller)})", value=roller_listesi, inline=False)
    
    await ctx.send(embed=embed)

@bot.command(name='kedi')
async def rastgele_kedi(ctx):
    try:
        response = requests.get("https://api.thecatapi.com/v1/images/search")
        data = response.json()
        
        if data and data[0].get('url'):
            kedi_url = data[0]['url']
            embed = discord.Embed(title="🐈 Rastgele Kedi!", color=0x9B59B6)
            embed.set_image(url=kedi_url)
            await ctx.send(embed=embed)
        else:
            await ctx.send("Üzgünüm, şu an kedi resmi çekilemiyor.")
            
    except Exception as e:
        print(f"Kedi hatası: {e}")
        await ctx.send("Resim servisine bağlanırken hata oluştu.")

@tasks.loop(hours=6)
async def otomatik_indirim():
    # Kayıtlı kanal ID'sini dosyadan çek
    kanal_id = kanal_yukle() # Bu fonksiyonun da tanımlı olduğundan emin olun!
    
    if kanal_id:
        kanal = bot.get_channel(kanal_id)
        if kanal:
            try:
                # CheapShark API isteği
                url = "https://www.cheapshark.com/api/1.0/deals?storeID=1&upperPrice=15&pageSize=3&sortBy=DealRating"
                response = requests.get(url)
                firsatlar = response.json()
                
                # HATA AYIKLAMA SATIRI
                print(f"DEBUG: API'den gelen indirim sayısı: {len(firsatlar)}")
                
                if response.status_code == 200 and firsatlar:
                    embed = discord.Embed(
                        title="🔔 Otomatik İndirim Alarmı!",
                        description="Şu an Steam'de kaçırılmayacak fırsatlar var:",
                        color=0xFF0000
                    )
                    
                    for oyun in firsatlar:
                        isim = oyun.get('title')
                        eski = oyun.get('normalPrice')
                        yeni = oyun.get('salePrice')
                        link = f"https://www.cheapshark.com/redirect?dealID={oyun.get('dealID')}"
                        
                        embed.add_field(
                            name=f"🏷️ {isim}",
                            value=f"~~${eski}~~ ➡️ **${yeni}**\n[Satın Al]({link})",
                            inline=False
                        )
                    
                    await kanal.send(embed=embed)
                    print(f"Bilgi: İndirim mesajı {kanal.name} kanalına gönderildi.")
                    
                elif response.status_code == 200 and not firsatlar:
                    print("UYARI: API ulaşıldı ancak beklenen kriterlerde indirim bulunamadı. Mesaj gönderilmedi.")
                else:
                    print(f"HATA: API'den kötü yanıt geldi. Durum kodu: {response.status_code}")
                    
            except requests.exceptions.RequestException as e:
                print(f"AĞ HATASI: CheapShark API'ye ulaşılamıyor. Hata: {e}")
            except Exception as e:
                print(f"Beklenmeyen Otomatik indirim hatası: {e}")
        else:
            print("HATA: Kayıtlı kanal bulunamadı veya botun yetkisi yok.")
    else:
        print("UYARI: İndirim kanalı henüz ayarlanmamış.")

@bot.command(name='indirim')
@commands.has_permissions(manage_channels=True) # Sadece "Kanalları Yönet" yetkisi olanlar kullanabilir!
async def indirim_ayarla(ctx, kanal: discord.TextChannel = None):
    if kanal is None:
        # Mevcut kayıtlı kanalı bulmaya çalış
        kayitli_id = kanal_yukle()
        durum_mesaji = "Henüz bir kanal ayarlanmamış."
        if kayitli_id:
            durum_mesaji = f"Şu anki bildirim kanalı: <#{kayitli_id}>"
            
        embed = discord.Embed(
            title="⚙️ Otomatik İndirim Ayarları",
            description=f"Bu komut sadece otomatik bildirim kanalını ayarlamak içindir.\n\n**Durum:** {durum_mesaji}\n\n**Nasıl Değiştirilir?**\n`!indirim #kanal` yazarak değiştirebilirsiniz.",
            color=discord.Color.orange()
        )
        await ctx.send(embed=embed)
        return

    kanal_kaydet(kanal.id)
    
    embed = discord.Embed(
        title="✅ Kurulum Başarılı!",
        description=f"Harika! Bundan sonra otomatik Steam indirimleri {kanal.mention} kanalına gönderilecek.",
        color=discord.Color.green()
    )
    embed.set_footer(text="Sistem şu an aktif ve 6 saatte bir kontrol yapacak.")
    await ctx.send(embed=embed)

@indirim_ayarla.error
async def indirim_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("⛔ Bu komutu kullanma yetkiniz yok. İndirimler otomatik olarak paylaşılacaktır.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("Lütfen bir kanal belirtin. Örn: `!indirim #genel`")

@bot.command(name='köpek')
async def rastgele_kopek(ctx):
    try:
        response = requests.get("https://dog.ceo/api/breeds/image/random")
        data = response.json()
        
        if data and data['status'] == 'success':
            kopek_url = data['message']
            embed = discord.Embed(title="🐕 Rastgele Köpek!", color=0x2ECC71)
            embed.set_image(url=kopek_url)
            await ctx.send(embed=embed)
        else:
            await ctx.send("Üzgünüm, şu an köpek resmi çekilemiyor.")
            
    except Exception as e:
        print(f"Köpek hatası: {e}")
        await ctx.send("Resim servisine bağlanırken hata oluştu.")

@bot.command(name='hava')
async def hava_durumu(ctx, *, sehir: str = None):
    if sehir is None:
        await ctx.send("Lütfen bir şehir adı belirtin! Örnek: `!hava Ankara`")
        return

    params = {
        'q': sehir,
        'appid': WEATHER_API_KEY,
        'units': 'metric', # Sıcaklığı Celsius (Santigrat) olarak almak için
        'lang': 'tr'
    }

    try:
        response = requests.get(WEATHER_URL, params=params)
        data = response.json()

        if data['cod'] == 200:
            sicaklik = data['main']['temp']
            hissedilen = data['main']['feels_like']
            aciklama = data['weather'][0]['description']
            nem = data['main']['humidity']

            embed = discord.Embed(
                title=f"☀️ {sehir.title()} Hava Durumu",
                color=0x3498DB # Mavi renk
            )
            embed.add_field(name="🌡️ Sıcaklık", value=f"{sicaklik}°C", inline=True)
            embed.add_field(name="🔥 Hissedilen", value=f"{hissedilen}°C", inline=True)
            embed.add_field(name="💧 Nem", value=f"%{nem}", inline=True)
            embed.add_field(name="☁️ Açıklama", value=f"{aciklama.capitalize()}", inline=False)

            await ctx.send(embed=embed)

        else:
            await ctx.send("Üzgünüm, bu şehir için hava durumu bilgisi bulunamadı.")

    except Exception as e:
        print(f"Hata: {e}")
        await ctx.send("Hava durumu servisine bağlanırken bir hata oluştu.")

@bot.command(name='yardım')
async def yardim_komutu(ctx):
    embed = discord.Embed(
        title="🐻 Ayıcık Bot Komut Listesi 🐻",
        description="Ayıcık'ın tüm yetenekleri aşağıdadır. Komutları `!` öneki ile kullanabilirsiniz.",
        color=0xFEE3F3
    )
    
    embed.add_field(
        name="🎮 Eğlence & Temel Komutlar",
        value=(
            "`!ping` ➡️ Botun gecikme süresini (ping) gösterir.\n"
            "`!zar` ➡️ Rastgele bir sayı atar (1-6).\n"
            "`!8ball <soru>` ➡️ Sihirli 8 topa soru sorar ve rastgele cevap alır.\n"
            "`!kedi` / `!köpek` ➡️ Sevimli bir kedi veya köpek resmi gönderir.\n"
            "`!seçenek <A B C...>` ➡️ Boşlukla ayrılan seçenekler arasından rastgele birini seçer."
        ),
        inline=False
    )
    
    embed.add_field(
        name="🛠️ Yönetim & Sorgulama Komutları",
        value=(
            "`!temizle <miktar>` ➡️ Kanalda belirtilen sayıda mesajı siler (Yetki gerektirir).\n"
            "`!hava <şehir>` ➡️ Belirtilen şehrin güncel hava durumunu gösterir.\n"
            "`!kimdir @kullanıcı` ➡️ Etiketlenen kullanıcı hakkında sunucu ve Discord bilgilerini gösterir.\n"
            "`!istatistik` ➡️ Botun sunucu sayısı ve gecikme süresi gibi teknik bilgilerini gösterir."
        ),
        inline=False
    )
    
    embed.add_field(
        name="📢 Geri Bildirim",
        value=(
            "`!destek` ➡️ Geliştiriciye hata veya öneri göndermek için butonlu bir pencere açar."
        ),
        inline=False
    )
    
    embed.set_footer(text=f"Tüm komutlar {ctx.guild.name} için güncellendi.")
    
    await ctx.send(embed=embed)

cevaplar_8ball = [
    "Kesinlikle evet!",
    "Evet, şüphesiz.",
    "Büyük ihtimalle evet.",
    "Görünüşe göre evet.",
    "Şu an söylemem zor, tekrar sor.",
    "Daha sonra tekrar sor.",
    "Sana şimdi söyleyemem.",
    "Pek sanmıyorum.",
    "Hayır gibi görünüyor.",
    "Kesinlikle hayır!"
]

@bot.command(name='8ball')
async def sekiz_ball(ctx, *, soru: str = None):
    if soru is None:
        await ctx.send("Lütfen bir soru sor! Örnek: `!8ball Bugün şanslı mıyım?`")
        return
    cevap = random.choice(cevaplar_8ball)
    await ctx.send(f"🔮 **Soru:** {soru}\n**Cevap:** {cevap}")

@bot.command()
@commands.has_permissions(manage_messages=True)
async def temizle(ctx, sayi: int = None):
    if sayi is None or sayi < 1:
        await ctx.send("Lütfen silinecek mesaj sayısını belirt! Örnek: `!temizle 10`")
        return
    if sayi > 100:
        await ctx.send("Bir seferde en fazla 100 mesaj silebilirsin!")
        return
    deleted = await ctx.channel.purge(limit=sayi + 1)
    msg = await ctx.send(f"🗑️ **{len(deleted) - 1}** mesaj silindi!")
    await msg.delete(delay=3)

@temizle.error
async def temizle_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Bu komutu kullanmak için 'Mesajları Yönet' yetkisine sahip olmalısın!")

try:
    with open('token.txt', 'r') as f:
        DISCORD_TOKEN = f.read().strip()
except FileNotFoundError:
    print("HATA: token.txt dosyası bulunamadı. Lütfen botun klasörüne ekleyin.")
    exit() 

if __name__ == "__main__":
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()

    bot.run(DISCORD_TOKEN)
