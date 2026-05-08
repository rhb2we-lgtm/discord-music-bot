import discord
from discord.ext import commands
import yt_dlp
import asyncio

# إعدادات الصلاحيات
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# إعدادات تشغيل الفيديو والصوت
YDL_OPTIONS = {'format': 'bestaudio', 'noplaylist': 'True'}
FFMPEG_OPTIONS = {'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5', 'options': '-vn'}

@bot.event
async def on_ready():
    print(f'✅ تم تشغيل البوت باسم: {bot.user.name}')

async def check_same_voice_channel(ctx):
    """التحقق من أن المستخدم في نفس الروم الصوتي مثل البوت - بدون رسائل"""
    if ctx.voice_client is None:
        await ctx.send("❌ البوت ليس متصلاً بأي روم صوتي حالياً.")
        return False
    
    if ctx.author.voice is None or ctx.author.voice.channel is None:
        await ctx.send("❌ يجب أن تكون متصلاً بروم صوتي أولاً!")
        return False
    
    if ctx.author.voice.channel.id != ctx.voice_client.channel.id:
        return False  # تجاهل الأمر بدون أي رسالة
    
    return True

@bot.command(name='ش')
async def play(ctx, *, search):
    if not ctx.author.voice:
        return await ctx.send("❌ يجب أن تكون في روم صوتي!")

    channel = ctx.author.voice.channel
    voice_client = ctx.voice_client

    if not voice_client:
        await channel.connect()
        voice_client = ctx.voice_client
    else:
        if ctx.author.voice.channel.id != voice_client.channel.id:
            return  # تجاهل الأمر بصمت - لا رسالة

    await ctx.send(f"🔍 جاري البحث عن: **{search}**")

    try:
        with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
            info = ydl.extract_info(f"ytsearch:{search}", download=False)
            if not info['entries']:
                return await ctx.send("❌ لم يتم العثور على نتائج!")
            url = info['entries'][0]['url']
            title = info['entries'][0]['title']
    except Exception as e:
        return await ctx.send(f"❌ حدث خطأ: {str(e)}")

    try:
        source = discord.FFmpegPCMAudio(url, **FFMPEG_OPTIONS)
        voice_client.play(source)
        await ctx.send(f"🎵 جاري التشغيل: **{title}**")
    except Exception as e:
        await ctx.send(f"❌ خطأ في التشغيل: {str(e)}")

@bot.command(name='س')
async def skip(ctx):
    if not await check_same_voice_channel(ctx):
        return
    
    if ctx.voice_client and ctx.voice_client.is_playing():
        ctx.voice_client.stop()
        await ctx.send("⏭️ تم التخطي!")
    else:
        await ctx.send("❌ لا توجد أغنية تشتغل!")

@bot.command(name='اوقف')
async def stop(ctx):
    if not await check_same_voice_channel(ctx):
        return
    
    if ctx.voice_client:
        await ctx.voice_client.disconnect()
        await ctx.send("👋 مع السلامة!")
    else:
        await ctx.send("❌ البوت غير متصل!")

@bot.command(name='حالة')
async def status(ctx):
    if ctx.voice_client:
        if ctx.voice_client.is_playing():
            status_text = "يشغل أغنية"
        else:
            status_text = "متصل ولا يشغل"
        await ctx.send(f"🎵 **{status_text}**\n📍 **{ctx.voice_client.channel.name}**")
    else:
        await ctx.send("❌ البوت غير متصل!")

bot.run('MTUwMTkwOTY4MzQ5NjE1NzIwNA.GeE1mQ.JHjdLjSGLQYkaWFaPiilEe35qW4168wQccqtdQ')