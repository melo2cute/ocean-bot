import discord
from discord.ext import commands
from dotenv import load_dotenv
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TOKEN")
import random
import json
import time
import asyncio
from discord.ui import View, Button, Select
load_dotenv()

intents = discord.Intents.default()
intents.message_content = True

import discord
from discord.ext import commands
import json
import os

# =========================
# 💾 プレイヤーデータ読み込み
# =========================

def load_players():

    if os.path.exists("players.json"):

        with open(
            "players.json",
            "r",
            encoding="utf-8"
        ) as f:

            return json.load(f)

    return {}

players = load_players()

# =========================
# ❤️ HP自然回復
# =========================

def recover_player(player):

    # 初回用
    if "last_recovery" not in player:
        player["last_recovery"] = time.time()

    if "max_hp" not in player:
        player["max_hp"] = 100

    now = time.time()

    interval = 300  # 5分ごとに1回復

    elapsed = now - player["last_recovery"]

    heal = int(elapsed // interval)

    if heal > 0:

        player["hp"] = min(
            player["hp"] + heal,
            player["max_hp"]
        )

        # 余り時間を繰り越す
        player["last_recovery"] += heal * interval


# =========================
# Bot設定
# =========================

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


# =========================
# 全コマンド前に自動回復
# =========================

@bot.before_invoke
async def before_any_command(ctx):

    user_id = str(ctx.author.id)

    # 初回データ
    if user_id not in players:

        players[user_id] = {
            "hp": 100,
            "max_hp": 100,
            "last_recovery": time.time()
        }

    player = players[user_id]

    recover_player(player)
    save_players()

@bot.event
async def on_ready():

    bot.loop.create_task(weather_loop())
    bot.loop.create_task(ranking_loop())

    print(f"{bot.user} が起動しました！")





fish_cooldowns = {}
sleep_cooldowns = {}

weather = "晴れ"

WEATHER_CHANNEL_ID = 1506072778833399898
RANKING_CHANNEL_ID = 1506194614032400504
weather_chances = {

    "晴れ": 40,
    "曇り": 25,
    "雨": 20,
    "嵐": 10,
    "流星夜": 4,
    "深淵嵐": 1

}
async def weather_loop():

    global weather

    await bot.wait_until_ready()

    while not bot.is_closed():

        roll = random.uniform(0, 100)

        current = 0

        for weather_name, chance in weather_chances.items():

            current += chance

            if roll <= current:

                weather = weather_name

                weather_icons = {

                    "晴れ": "☀️",
                    "曇り": "☁️",
                    "雨": "🌧️",
                    "嵐": "⛈️",
                    "流星夜": "🌌",
                    "深淵嵐": "🌀"

                }

                icon = weather_icons.get(weather, "🌊")

                channel = bot.get_channel(WEATHER_CHANNEL_ID)

                if channel:

                    await channel.send(
                        f"{icon} 天候が『{weather}』に変化しました！"
                    )

                print(f"天候変更: {weather}")

                break

        await asyncio.sleep(3600)
async def ranking_loop():

    await bot.wait_until_ready()

    while not bot.is_closed():

        channel = bot.get_channel(RANKING_CHANNEL_ID)

        if channel:

            # =========================
            # 💰 所持金ランキング
            # =========================

            money_ranking = []

            for user_id, player in players.items():

                money = player.get("money", 0)

                money_ranking.append(
                    (user_id, money)
                )

            money_ranking.sort(
                key=lambda x: x[1],
                reverse=True
            )

            money_text = "💰 所持金ランキング\n\n"

            rank = 1

            for user_id, money in money_ranking[:10]:

                try:

                    user = await bot.fetch_user(
                        int(user_id)
                    )

                    username = user.name

                except:

                    username = "Unknown"

                money_text += (
                    f"{rank}位 - "
                    f"{username} : "
                    f"{money}G\n"
                )

                rank += 1

            # =========================
            # 📖 図鑑ランキング
            # =========================

            dex_ranking = []

            total_fish = 0

            for fish_list in fish_areas.values():

                total_fish += len(fish_list)

            for user_id, player in players.items():

                dex_count = len(
                    player.get("dex", [])
                )

                dex_ranking.append(
                    (user_id, dex_count)
                )

            dex_ranking.sort(
                key=lambda x: x[1],
                reverse=True
            )

            dex_text = (
                "📖 図鑑完成度ランキング\n\n"
            )

            rank = 1

            for user_id, dex_count in dex_ranking[:10]:

                try:

                    user = await bot.fetch_user(
                        int(user_id)
                    )

                    username = user.name

                except:

                    username = "Unknown"

                dex_text += (
                    f"{rank}位 - "
                    f"{username} : "
                    f"{dex_count}/{total_fish}\n"
                )

                rank += 1

            # =========================
            # 🎖️ レベルランキング
            # =========================

            level_ranking = []

            for user_id, player in players.items():

                level = player.get("level", 1)

                level_ranking.append(
                    (user_id, level)
                )

            level_ranking.sort(
                key=lambda x: x[1],
                reverse=True
            )

            level_text = (
                "🎖️ レベルランキング\n\n"
            )

            rank = 1

            for user_id, level in level_ranking[:10]:

                try:

                    user = await bot.fetch_user(
                        int(user_id)
                    )

                    username = user.name

                except:

                    username = "Unknown"

                level_text += (
                    f"{rank}位 - "
                    f"{username} : "
                    f"Lv.{level}\n"
                )

                rank += 1

            await channel.send(
                "🏆 3時間ごとのランキング発表！"
            )

            await channel.send(money_text)
            await channel.send(dex_text)
            await channel.send(level_text)

        await asyncio.sleep(10800)
fish_areas = {

    "浅瀬": [

        # ★

        {
            "name": "泡ヒレイワシ",
            "price": 20,
            "exp": 5,
            "rarity": "★"
        },

        {
            "name": "砂跳びハゼ",
            "price": 20,
            "exp": 5,
            "rarity": "★"
        },

        {
            "name": "潮風アジ",
            "price": 20,
            "exp": 5,
            "rarity": "★"
        },

        {
            "name": "小波サバ",
            "price": 20,
            "exp": 5,
            "rarity": "★"
        },

        {
            "name": "白腹コノシロ",
            "price": 20,
            "exp": 5,
            "rarity": "★"
        },



        # ★★

        {
            "name": "青縞カマス",
            "price": 45,
            "exp": 10,
            "rarity": "★★"
        },

        {
            "name": "波追いサヨリ",
            "price": 45,
            "exp": 10,
            "rarity": "★★"
        },

        {
            "name": "潮灯タイ",
            "price": 45,
            "exp": 10,
            "rarity": "★★"
        },

        {
            "name": "海泡フグ",
            "price": 45,
            "exp": 10,
            "rarity": "★★"
        },

        {
            "name": "銀尾ニシン",
            "price": 45,
            "exp": 10,
            "rarity": "★★"
        },



        # ★★★

        {
            "name": "蒼羽カツオ",
            "price": 90,
            "exp": 20,
            "rarity": "★★★"
        },

        {
            "name": "白波エイ",
            "price": 90,
            "exp": 20,
            "rarity": "★★★"
        },

        {
            "name": "潮流マグロ",
            "price": 90,
            "exp": 20,
            "rarity": "★★★"
        },

        {
            "name": "夕凪ブリ",
            "price": 90,
            "exp": 20,
            "rarity": "★★★"
        },

        {
            "name": "珊瑚ツムギ",
            "price": 90,
            "exp": 20,
            "rarity": "★★★"
        },



        # ★★★★

        {
            "name": "星砂リュウグウ",
            "price": 180,
            "exp": 40,
            "rarity": "★★★★"
        },

        {
            "name": "蒼鱗オオカジキ",
            "price": 180,
            "exp": 40,
            "rarity": "★★★★"
        },

        {
            "name": "月潮シャーク",
            "price": 180,
            "exp": 40,
            "rarity": "★★★★"
        },

        {
            "name": "海王クロダイ",
            "price": 180,
            "exp": 40,
            "rarity": "★★★★"
        },



        # ★★★★★

        {
            "name": "泡冠レヴィア",
            "price": 400,
            "exp": 90,
            "rarity": "★★★★★"
        },

        {
            "name": "白夜シーサーペント",
            "price": 400,
            "exp": 90,
            "rarity": "★★★★★"
        },

        {
            "name": "蒼天フィンロード",
            "price": 400,
            "exp": 90,
            "rarity": "★★★★★"
        }

    ],

    "沖合": [

    # ★

    {
        "name": "遠波イサキ",
        "price": 30,
        "exp": 7,
        "rarity": "★"
    },

    {
        "name": "青潮サワラ",
        "price": 30,
        "exp": 7,
        "rarity": "★"
    },

    {
        "name": "潮群イワナギ",
        "price": 30,
        "exp": 7,
        "rarity": "★"
    },

    {
        "name": "白帆アジ",
        "price": 30,
        "exp": 7,
        "rarity": "★"
    },

    {
        "name": "沖跳びサバ",
        "price": 30,
        "exp": 7,
        "rarity": "★"
    },


    # ★★

    {
        "name": "霧尾シイラ",
        "price": 68,
        "exp": 14,
        "rarity": "★★"
    },

    {
        "name": "海燕マグロ",
        "price": 68,
        "exp": 14,
        "rarity": "★★"
    },

    {
        "name": "風切りトビウオ",
        "price": 68,
        "exp": 14,
        "rarity": "★★"
    },

    {
        "name": "青刃カマス",
        "price": 68,
        "exp": 14,
        "rarity": "★★"
    },

    {
        "name": "渦巻ガツオ",
        "price": 68,
        "exp": 14,
        "rarity": "★★"
    },


    # ★★★

    {
        "name": "蒼牙バラクーダ",
        "price": 135,
        "exp": 28,
        "rarity": "★★★"
    },

    {
        "name": "銀嵐マンタ",
        "price": 135,
        "exp": 28,
        "rarity": "★★★"
    },

    {
        "name": "海鳴ハンマー",
        "price": 135,
        "exp": 28,
        "rarity": "★★★"
    },

    {
        "name": "白影カジキ",
        "price": 135,
        "exp": 28,
        "rarity": "★★★"
    },

    {
        "name": "黒潮ドラフト",
        "price": 135,
        "exp": 28,
        "rarity": "★★★"
    },


    # ★★★★

    {
        "name": "雷牙シャーク",
        "price": 270,
        "exp": 56,
        "rarity": "★★★★"
    },

    {
        "name": "群青ホエール",
        "price": 270,
        "exp": 56,
        "rarity": "★★★★"
    },

    {
        "name": "海裂ドラゴンフィン",
        "price": 270,
        "exp": 56,
        "rarity": "★★★★"
    },

    {
        "name": "蒼雷オクトレイ",
        "price": 270,
        "exp": 56,
        "rarity": "★★★★"
    },


    # ★★★★★

    {
        "name": "終航ヴァルシャーク",
        "price": 600,
        "exp": 126,
        "rarity": "★★★★★"
    },

    {
        "name": "海帝ネプトル",
        "price": 600,
        "exp": 126,
        "rarity": "★★★★★"
    },

    {
        "name": "蒼嵐ティタノフィン",
        "price": 600,
        "exp": 126,
        "rarity": "★★★★★"
    }

],
"川": [

    # ★

    {
        "name": "清流アユ",
        "price": 36,
        "exp": 8,
        "rarity": "★"
    },

    {
        "name": "小滝イワナ",
        "price": 36,
        "exp": 8,
        "rarity": "★"
    },

    {
        "name": "岩影ヤマメ",
        "price": 36,
        "exp": 8,
        "rarity": "★"
    },

    {
        "name": "白腹ニジマス",
        "price": 36,
        "exp": 8,
        "rarity": "★"
    },

    {
        "name": "青川ドジョウ",
        "price": 36,
        "exp": 8,
        "rarity": "★"
    },


    # ★★

    {
        "name": "月影コイ",
        "price": 81,
        "exp": 17,
        "rarity": "★★"
    },

    {
        "name": "水紋ウグイ",
        "price": 81,
        "exp": 17,
        "rarity": "★★"
    },

    {
        "name": "翠流ナマズ",
        "price": 81,
        "exp": 17,
        "rarity": "★★"
    },

    {
        "name": "朝霧ハヤ",
        "price": 81,
        "exp": 17,
        "rarity": "★★"
    },

    {
        "name": "川霊フナ",
        "price": 81,
        "exp": 17,
        "rarity": "★★"
    },


    # ★★★

    {
        "name": "銀河サーモン",
        "price": 162,
        "exp": 34,
        "rarity": "★★★"
    },

    {
        "name": "深緑イトウ",
        "price": 162,
        "exp": 34,
        "rarity": "★★★"
    },

    {
        "name": "渓谷ライギョ",
        "price": 162,
        "exp": 34,
        "rarity": "★★★"
    },

    {
        "name": "蒼川パイク",
        "price": 162,
        "exp": 34,
        "rarity": "★★★"
    },

    {
        "name": "白滝チョウザメ",
        "price": 162,
        "exp": 34,
        "rarity": "★★★"
    },


    # ★★★★

    {
        "name": "水晶アロワナ",
        "price": 324,
        "exp": 68,
        "rarity": "★★★★"
    },

    {
        "name": "霧川ドラゴン",
        "price": 324,
        "exp": 68,
        "rarity": "★★★★"
    },

    {
        "name": "古流キングサーモン",
        "price": 324,
        "exp": 68,
        "rarity": "★★★★"
    },

    {
        "name": "幻渓オオナマズ",
        "price": 324,
        "exp": 68,
        "rarity": "★★★★"
    },


    # ★★★★★

    {
        "name": "河王ミズチ",
        "price": 720,
        "exp": 153,
        "rarity": "★★★★★"
    },

    {
        "name": "天滝リヴァイア",
        "price": 720,
        "exp": 153,
        "rarity": "★★★★★"
    },

    {
        "name": "白神スカイフィン",
        "price": 720,
        "exp": 153,
        "rarity": "★★★★★"
    }

    ],

    "サンゴ礁": [

    # ★

    {"name": "珊瑚スズメ", "price": 44, "exp": 11, "rarity": "★"},
    {"name": "虹尾クマノミ", "price": 44, "exp": 11, "rarity": "★"},
    {"name": "白花チョウチョ", "price": 44, "exp": 11, "rarity": "★"},
    {"name": "碧海ベラ", "price": 44, "exp": 11, "rarity": "★"},
    {"name": "南風ハギ", "price": 44, "exp": 11, "rarity": "★"},

    # ★★

    {"name": "太陽エンゼル", "price": 99, "exp": 22, "rarity": "★★"},
    {"name": "紅珊瑚タイ", "price": 99, "exp": 22, "rarity": "★★"},
    {"name": "蒼礁バタフライ", "price": 99, "exp": 22, "rarity": "★★"},
    {"name": "南海モンガラ", "price": 99, "exp": 22, "rarity": "★★"},
    {"name": "波彩パロット", "price": 99, "exp": 22, "rarity": "★★"},

    # ★★★

    {"name": "極彩マンタ", "price": 198, "exp": 44, "rarity": "★★★"},
    {"name": "七色ドラゴネット", "price": 198, "exp": 44, "rarity": "★★★"},
    {"name": "珊瑚シャーク", "price": 198, "exp": 44, "rarity": "★★★"},
    {"name": "楽園ライオン", "price": 198, "exp": 44, "rarity": "★★★"},
    {"name": "翡翠モレイ", "price": 198, "exp": 44, "rarity": "★★★"},

    # ★★★★

    {"name": "天海オパールフィン", "price": 396, "exp": 88, "rarity": "★★★★"},
    {"name": "紅玉セラフィム", "price": 396, "exp": 88, "rarity": "★★★★"},
    {"name": "楽園クリスタルレイ", "price": 396, "exp": 88, "rarity": "★★★★"},
    {"name": "珊瑚皇シードラゴン", "price": 396, "exp": 88, "rarity": "★★★★"},

    # ★★★★★

    {"name": "星海アクアリオン", "price": 880, "exp": 198, "rarity": "★★★★★"},
    {"name": "虹冠ルミナス", "price": 880, "exp": 198, "rarity": "★★★★★"},
    {"name": "楽園セレスティア", "price": 880, "exp": 198, "rarity": "★★★★★"}

],

"深海": [

    # ★

    {"name": "闇底タラ", "price": 56, "exp": 14, "rarity": "★"},
    {"name": "深藍クラゲ", "price": 56, "exp": 14, "rarity": "★"},
    {"name": "黒潮ゲンゲ", "price": 56, "exp": 14, "rarity": "★"},
    {"name": "海溝アンコウ", "price": 56, "exp": 14, "rarity": "★"},
    {"name": "深海イカナゴ", "price": 56, "exp": 14, "rarity": "★"},

    # ★★

    {"name": "蒼闇ラブカ", "price": 126, "exp": 28, "rarity": "★★"},
    {"name": "深眠ホウライ", "price": 126, "exp": 28, "rarity": "★★"},
    {"name": "黒牙ハダカ", "price": 126, "exp": 28, "rarity": "★★"},
    {"name": "夜光ダルマ", "price": 126, "exp": 28, "rarity": "★★"},
    {"name": "深淵メンダコ", "price": 126, "exp": 28, "rarity": "★★"},

    # ★★★

    {"name": "深航リュウグウ", "price": 252, "exp": 56, "rarity": "★★★"},
    {"name": "奈落オウムガイ", "price": 252, "exp": 56, "rarity": "★★★"},
    {"name": "深星デビルフィッシュ", "price": 252, "exp": 56, "rarity": "★★★"},
    {"name": "黒海マンティス", "price": 252, "exp": 56, "rarity": "★★★"},
    {"name": "深淵グソク", "price": 252, "exp": 56, "rarity": "★★★"},

    # ★★★★

    {"name": "冥海アビサル", "price": 504, "exp": 112, "rarity": "★★★★"},
    {"name": "漆黒タイタンイール", "price": 504, "exp": 112, "rarity": "★★★★"},
    {"name": "深王ネクロフィン", "price": 504, "exp": 112, "rarity": "★★★★"},
    {"name": "奈落クラーケン", "price": 504, "exp": 112, "rarity": "★★★★"},

    # ★★★★★

    {"name": "深海皇ヴォイド", "price": 1120, "exp": 252, "rarity": "★★★★★"},
    {"name": "終淵アポカリス", "price": 1120, "exp": 252, "rarity": "★★★★★"},
    {"name": "冥王アビスロード", "price": 1120, "exp": 252, "rarity": "★★★★★"}

],

"幻の島": [

    # ★

    {"name": "ミラージュフィン", "price": 100, "exp": 25, "rarity": "★"},
    {"name": "ルナスケイル", "price": 100, "exp": 25, "rarity": "★"},
    {"name": "エーテルテイル", "price": 100, "exp": 25, "rarity": "★"},
    {"name": "ソルミラ", "price": 100, "exp": 25, "rarity": "★"},
    {"name": "フェアリア", "price": 100, "exp": 25, "rarity": "★"},

    # ★★

    {"name": "グリントレイ", "price": 225, "exp": 55, "rarity": "★★"},
    {"name": "ネビュラフィッシュ", "price": 225, "exp": 55, "rarity": "★★"},
    {"name": "オーロラヴェール", "price": 225, "exp": 55, "rarity": "★★"},
    {"name": "セレスフィン", "price": 225, "exp": 55, "rarity": "★★"},
    {"name": "ファントムコア", "price": 225, "exp": 55, "rarity": "★★"},

    # ★★★

    {"name": "アストラリーフ", "price": 450, "exp": 110, "rarity": "★★★"},
    {"name": "ゼニスドラフト", "price": 450, "exp": 110, "rarity": "★★★"},
    {"name": "ルミナヴォイド", "price": 450, "exp": 110, "rarity": "★★★"},
    {"name": "クロノウェーブ", "price": 450, "exp": 110, "rarity": "★★★"},
    {"name": "エクリプシア", "price": 450, "exp": 110, "rarity": "★★★"},

    # ★★★★

    {"name": "ヴェルサリオン", "price": 900, "exp": 220, "rarity": "★★★★"},
    {"name": "ノクスミラージュ", "price": 900, "exp": 220, "rarity": "★★★★"},
    {"name": "アルカディアレイ", "price": 900, "exp": 220, "rarity": "★★★★"},
    {"name": "エターナフィン", "price": 900, "exp": 220, "rarity": "★★★★"},

    # ★★★★★

    {"name": "オリジンノヴァ", "price": 2000, "exp": 500, "rarity": "★★★★★"},
    {"name": "カオスレムナント", "price": 2000, "exp": 500, "rarity": "★★★★★"},
    {"name": "星界アストレア", "price": 2000, "exp": 500, "rarity": "★★★★★"}

]


}
rarity_chances = {

    "浅瀬": {
        "★": 78,
        "★★": 18,
        "★★★": 3.5,
        "★★★★": 0.4,
        "★★★★★": 0.1
    },

    "沖合": {
        "★": 74,
        "★★": 20,
        "★★★": 5,
        "★★★★": 0.8,
        "★★★★★": 0.2
    },

    "川": {
        "★": 70,
        "★★": 22,
        "★★★": 6,
        "★★★★": 1.5,
        "★★★★★": 0.5
    },

    "サンゴ礁": {
        "★": 64,
        "★★": 24,
        "★★★": 9,
        "★★★★": 2.5,
        "★★★★★": 0.5
    },

    "深海": {
        "★": 58,
        "★★": 27,
        "★★★": 11,
        "★★★★": 3.5,
        "★★★★★": 0.5
    },

    "幻の島": {
        "★": 52,
        "★★": 30,
        "★★★": 12,
        "★★★★": 5,
        "★★★★★": 1
    }

}

area_hp_costs = {

    "浅瀬": 10,
    "沖合": 15,
    "川": 20,
    "サンゴ礁": 28,
    "深海": 40,
    "幻の島": 55

}

areas = [
    "浅瀬",
    "沖合",
    "川",
    "サンゴ礁",
    "深海",
    "幻の島"
]

boats = {

    "ボロ舟": {
        "price": 0,
        "areas": ["浅瀬"]
    },

    "小型ボート": {
        "price": 8000,
        "areas": ["浅瀬", "沖合"]
    },

    "川渡り船": {
        "price": 20000,
        "areas": ["浅瀬", "沖合", "川"]
    },

    "珊瑚巡航船": {
        "price": 55000,
        "areas": ["浅瀬", "沖合", "川", "サンゴ礁"]
    },

    "深海漁船": {
        "price": 140000,
        "areas": ["浅瀬", "沖合", "川", "サンゴ礁", "深海"]
    },

    "幻海探索船": {
        "price": 400000,
        "areas": ["浅瀬", "沖合", "川", "サンゴ礁", "深海", "幻の島"]
    }

}

rods = {

    "木の棒の釣り竿": {
        "price": 0,
        "bonus": 0
    },

    "初心者の竿": {
        "price": 5000,
        "bonus": 2
    },

    "漁師の竿": {
        "price": 18000,
        "bonus": 5
    },

    "深海カーボンロッド": {
        "price": 55000,
        "bonus": 10
    },

    "幻海の神竿": {
        "price": 140000,
        "bonus": 18
    }

}

beds = {

    "ボロ布団": {
        "heal": 30,
        "price": 0
    },

    "木製ベッド": {
        "heal": 70,
        "price": 2500
    },

    "ふかふかベッド": {
        "heal": 150,
        "price": 12000
    },

    "深海ラグジュアリーベッド": {
        "heal": 300,
        "price": 45000
    },

    "幻海の安眠ベッド": {
        "heal": "full",
        "price": 120000
    }

}

kitchens = {

    "小さなコンロ": {
        "price": 6000,
        "effect": "食事回復 +5%"
    },

    "漁師の台所": {
        "price": 28000,
        "effect": "食事回復 +15%"
    },

    "燻製ラック": {
        "price": 90000,
        "effect": "魚売値 +10%"
    },

    "高級燻製窯": {
        "price": 220000,
        "effect": "魚売値 +15%"
    },

    "深海熟成庫": {
        "price": 480000,
        "effect": "深海魚売値 +20%"
    }

}


foods = {

    "干し魚": {
        "price": 60,
        "heal": 10
    },

    "焼き魚": {
        "price": 180,
        "heal": 25
    },

    "海鮮スープ": {
        "price": 450,
        "heal": 55
    },

    "漁師プレート": {
        "price": 950,
        "heal": 110
    },

    "豪華海鮮丼": {
        "price": 2100,
        "heal": 220
    },

    "深海祝祭鍋": {
        "price": 5000,
        "heal": 500
    }

}



artifacts = {

    # =========================
    # ⚪ N
    # =========================

    "古びた浮き": {
        "rarity": "N",
        "effect": "HP消費 -2%"
    },

    "小さな潮石": {
        "rarity": "N",
        "effect": "売値 +1%"
    },

    "漁師の手袋": {
        "rarity": "N",
        "effect": "EXP +2%"
    },

    "錆びたコンパス": {
        "rarity": "N",
        "effect": "★★★率 +0.2%"
    },

    # =========================
    # 🔵 R
    # =========================

    "潮流コンパス": {
        "rarity": "R",
        "effect": "★★★★率 +0.5%"
    },

    "青海結晶": {
        "rarity": "R",
        "effect": "売値 +3%"
    },

    "深海ランタン": {
        "rarity": "R",
        "effect": "HP消費 -5%"
    },

    "イルカの鈴": {
        "rarity": "R",
        "effect": "イベント率 +2%"
    },

    # =========================
    # 🟣 SR
    # =========================

    "星海の欠片": {
        "rarity": "SR",
        "effect": "★★★★★率 +0.3%"
    },

    "深淵探知機": {
        "rarity": "SR",
        "effect": "イベント率 +5%"
    },

    "嵐呼びの角笛": {
        "rarity": "SR",
        "effect": "深淵嵐時レア率UP"
    },

    "海神の護符": {
        "rarity": "SR",
        "effect": "EXP +8%"
    },

    # =========================
    # 🟡 SSR
    # =========================

    "海王の紋章": {
        "rarity": "SSR",
        "effect": "全レア率微増"
    },

    "星界羅針盤": {
        "rarity": "SSR",
        "effect": "幻の島で★★★★以上UP"
    },

    "深淵竜の瞳": {
        "rarity": "SSR",
        "effect": "深海魚売値 +20%"
    },

    "流星核": {
        "rarity": "SSR",
        "effect": "流星夜効果強化"
    },

    # =========================
    # 🔴 UR
    # =========================

    "オリジンコア": {
        "rarity": "UR",
        "effect": "★★★★★率 +1%"
    },

    "深淵神の王冠": {
        "rarity": "UR",
        "effect": "イベント率大幅UP"
    },

    "虚空航海図": {
        "rarity": "UR",
        "effect": "深淵嵐率UP"
    },

    "星海心臓": {
        "rarity": "UR",
        "effect": "5%でHP消費0"
    }

}

artifact_rarities = {

    "N": 70,
    "R": 22,
    "SR": 6,
    "SSR": 1.8,
    "UR": 0.2

}

def save_players():
    with open("players.json", "w", encoding="utf-8") as f:
        json.dump(players, f, indent=4)


def create_player_data():
    return {
        "hp": 100,
        "max_hp": 100,
        "money": 0,
        "level": 1,
        "exp": 0,
        "area": "浅瀬",
        "boat": "ボロ舟",
        "rod": "木の棒の釣り竿",
        "bed": "ボロ布団",
        "kitchen": "なし",
        "dex": [],
        "inventory": [],
        "artifacts": [],
        "artifact_equipped": [],
        "gacha_stone": 0
    }
@bot.command()
async def fish(ctx):

    user_id = str(ctx.author.id)

    current_time = time.time()

    if user_id in fish_cooldowns:

        remaining = 3 - (
            current_time - fish_cooldowns[user_id]
        )

        if remaining > 0:

            await ctx.send(
                f"⏳ あと {remaining:.1f} 秒待って！"
            )

            return

    if user_id not in players:

        players[user_id] = create_player_data()

    player = players[user_id]

    default_data = create_player_data()

    for key, value in default_data.items():

        if key not in player:

            player[key] = value

    current_area = player["area"]

    hp_cost = area_hp_costs[current_area]

    if player["hp"] < hp_cost:

        await ctx.send(
            f"💧体力がなくて釣りできない...！\n\n"
            f"必要HP: {hp_cost}\n"
            f"現在HP: {player['hp']}"
        )

        return

    rod_name = player["rod"]

    rod_bonus = rods[rod_name]["bonus"]

    rarity_data = rarity_chances[current_area].copy()

    # =========================
    # 🌌 遺物効果
    # =========================

    equipped_artifacts = player.get(
        "artifact_equipped",
        []
    )

    sell_bonus = 0

    for artifact_name in equipped_artifacts:

        # ★★★★★率UP

        if artifact_name == "オリジンコア":

            rarity_data["★★★★★"] += 1

        elif artifact_name == "星海の欠片":

            rarity_data["★★★★★"] += 0.3

        # ★★★★率UP

        elif artifact_name == "潮流コンパス":

            rarity_data["★★★★"] += 0.5

        # 売値UP

        elif artifact_name == "小さな潮石":

            sell_bonus += 1

        elif artifact_name == "青海結晶":

            sell_bonus += 3

        # HP消費軽減

        elif artifact_name == "古びた浮き":

            hp_cost *= 0.98

        elif artifact_name == "深海ランタン":

            hp_cost *= 0.95

    hp_cost = max(1, int(hp_cost))

    # =========================
    # 🎣 竿ボーナス
    # =========================

    rarity_data["★"] = max(
    1,
    rarity_data["★"] - rod_bonus
    )
    rarity_data["★★"] += rod_bonus * 0.5
    rarity_data["★★★"] += rod_bonus * 0.3
    rarity_data["★★★★"] += rod_bonus * 0.15
    rarity_data["★★★★★"] += rod_bonus * 0.05

    # ☁️ 曇り

    if weather == "曇り":

        rarity_data["★★"] += 8
        rarity_data["★★★"] += 3

    # 🌧️ 雨

    elif weather == "雨":

        if current_area == "川":

            rarity_data["★★★"] += 8
            rarity_data["★★★★"] += 2

    # ⛈️ 嵐

    elif weather == "嵐":

        if current_area == "深海":

            rarity_data["★★★★"] += 6
            rarity_data["★★★★★"] += 1

    # 🌌 流星夜

    elif weather == "流星夜":

        rarity_data["★★★★"] += 4
        rarity_data["★★★★★"] += 1.5

    # 🌀 深淵嵐

    elif weather == "深淵嵐":

        if current_area == "幻の島":

            rarity_data["★★★★"] += 10
            rarity_data["★★★★★"] += 5

    # 🌊 幻の島★5封印

    if current_area == "幻の島":

        if weather != "深淵嵐":

            rarity_data["★★★★★"] = 0

        # =========================
    # ⚖️ マイナス補正防止
    # =========================

    for rarity in rarity_data:

        if rarity_data[rarity] < 0:

            rarity_data[rarity] = 0


        # =========================
    # 📊 確率正規化
    # =========================

    total = sum(rarity_data.values())

    for rarity in rarity_data:

        rarity_data[rarity] = (
            rarity_data[rarity] / total * 100
        )

    # =========================
    # 🎲 レア度抽選
    # =========================

    roll = random.uniform(0, 100)

    current = 0

    selected_rarity = "★"

    for rarity, chance in rarity_data.items():

        current += chance

        if roll <= current:

            selected_rarity = rarity

            break

    # =========================
    # 🐟 魚抽選
    # =========================

    possible_fish = []

    for fish_data in fish_areas[current_area]:

        if fish_data["rarity"] == selected_rarity:

            possible_fish.append(fish_data)

    # ← for終了後に判定
    if len(possible_fish) == 0:

        await ctx.send("🌊 魚影が見つからなかった…")
        return

    fish = random.choice(possible_fish)

    # =========================
    # 🌈 レア演出
    # =========================

    rarity_message = ""

    if fish["rarity"] == "★★★★":

        rarity_message = (
            "✨ 激レアフィッシュ！！\n"
        )

    elif fish["rarity"] == "★★★★★":

        rarity_message = (
            "🌈🌈🌈 LEGEND FISH!! 🌈🌈🌈\n"
        )

        if current_area == "幻の島":

            rarity_message += (
                "🌌 幻の存在を釣り上げた！！\n"
            )

    # =========================
    # 📖 図鑑
    # =========================

    new_fish_message = ""

    if fish["name"] not in player["dex"]:

        player["dex"].append(fish["name"])

        new_fish_message = (
            f"\n\n🎉 新種発見！\n"
            f"📖 {fish['name']} が図鑑登録された！"
        )

    # =========================
    # 💰 報酬
    # =========================

    player["hp"] -= hp_cost

    earned_money = int(
        fish["price"] * (
            1 + sell_bonus / 100
        )
    )

    player["money"] += earned_money

    player["exp"] += fish["exp"]

    # =========================
    # 💎 ガチャ石
    # =========================

    gacha_message = ""

    stone_chance = 0

    if fish["rarity"] == "★★★★":

        stone_chance = 10

    elif fish["rarity"] == "★★★★★":

        stone_chance = 40

    if weather == "深淵嵐":

        stone_chance *= 2

    if random.uniform(0, 100) <= stone_chance:

        stones = random.randint(1, 3)

        player["gacha_stone"] += stones

        gacha_message = (
            f"\n💎 深海結晶 +{stones}"
        )

    # =========================
    # 🎖️ レベルアップ
    # =========================

    level_up_message = ""

    while player["exp"] >= (
        player["level"] * 100
    ):

        player["exp"] -= (
            player["level"] * 100
        )

        player["level"] += 1

        player["max_hp"] += 5

        player["hp"] = player["max_hp"]

        level_up_message = (
            f"\n🎉 レベルアップ！\n"
            f"Lv.{player['level']} になった！\n"
            f"❤️ 最大HP +5"
        )

    # =========================
    # 🌊 イベント
    # =========================

    event_message = ""

    event_roll = random.uniform(0, 100)

    # 深淵の主

    if event_roll <= 0.1:

        bonus = random.randint(
            10000,
            30000
        )

        player["money"] += bonus

        event_message = (
            "\n🌊 海が割れた…"
            "\n👁️ 深淵の主が姿を現した…"
            f"\n💰 {bonus}G を獲得！！"
        )

    # 沈没船

    elif event_roll <= 3.1:

        bonus = random.randint(
            500,
            3000
        )

        player["money"] += bonus

        event_message = (
            "\n🎁 沈没船を発見！"
            f"\n💰 {bonus}G を獲得！"
        )

    # 海神の祝福

    elif event_roll <= 5.1:

        bonus_exp = random.randint(
            50,
            150
        )

        player["exp"] += bonus_exp

        event_message = (
            "\n✨ 海神の祝福を受けた！"
            f"\n✨ EXP +{bonus_exp}"
        )

    # イルカ

    elif event_roll <= 7.1:

        player["lucky"] = True

        event_message = (
            "\n🐬 イルカの群れが現れた！"
            "\n✨ 次回の釣りでレア率UP！"
        )

    # 流星の海

    elif event_roll <= 8.1:

        player["star_bonus"] = True

        event_message = (
            "\n🌌 流星の海が広がっている…"
            "\n🌠 次回の釣りで★★★★★率UP！"
        )

    # サメ

    elif event_roll <= 9.1:

        damage = random.randint(
            30,
            70
        )

        player["hp"] -= damage

        if player["hp"] < 1:

            player["hp"] = 1

        event_message = (
            "\n🦈 巨大サメに襲われた！"
            f"\n💥 HP -{damage}"
        )

    # =========================
    # 💾 保存
    # =========================

    fish_cooldowns[user_id] = time.time()

    save_players()

    # =========================
    # 📨 メッセージ
    # =========================

    await ctx.send(

        f"{rarity_message}\n"

        f"🎣 {fish['name']} "
        f"[{fish['rarity']}] を釣った！\n"

        f"💰 {earned_money}G獲得！\n"

        f"✨ EXP +{fish['exp']}\n"

        f"💨 HP -{hp_cost}\n\n"

        f"❤️ HP: "
        f"{player['hp']}/"
        f"{player['max_hp']}\n"

        f"💰 所持金: "
        f"{player['money']}G\n"

        f"🎖️ Lv: "
        f"{player['level']}\n"

        f"✨ EXP: "
        f"{player['exp']}/"
        f"{player['level'] * 100}\n"

        f"📍 現在地: "
        f"{player['area']}"

        f"{level_up_message}"

        f"{new_fish_message}"

        f"{event_message}"

        f"{gacha_message}"
    )
@bot.command()
async def log(ctx):

    user_id = str(ctx.author.id)

    if user_id not in players:
        players[user_id] = create_player_data()

    player = players[user_id]

    default_data = create_player_data()

    for key, value in default_data.items():
        if key not in player:
            player[key] = value

    await ctx.send(
        f"📖 {ctx.author.mention} の航海記録\n\n"
        f"❤️ HP: {player['hp']}/{player['max_hp']}\n"
        f"💰 所持金: {player['money']}G\n"
        f"🎖️ Lv: {player['level']}\n"
        f"✨ EXP: {player['exp']}"
        f"\n📍 現在地: {player['area']}"
        f"\n🚢 船: {player['boat']}"
        f"\n🎣 竿: {player['rod']}"
    )
@bot.command()
async def move(ctx, *, area):

    area = area.strip()

    user_id = str(ctx.author.id)

    if user_id not in players:
        players[user_id] = create_player_data()

    player = players[user_id]

    default_data = create_player_data()

    for key, value in default_data.items():
        if key not in player:
            player[key] = value

    if area not in areas:
        await ctx.send("その海域は存在しません。")
        return

    player_boat = player["boat"]

    allowed_areas = boats[player_boat]["areas"]

    if area not in allowed_areas:
        await ctx.send("🚫 今の船ではその海域へ行けない...")
        return
        

    player["area"] = area

    save_players()

    await ctx.send(f"🌊 {area} に移動しました！")


@bot.command()
async def shop(ctx):

    # =========================
    # 🚢 船ショップボタン
    # =========================

    boat_button = Button(
        label="🚢 船ショップ",
        style=discord.ButtonStyle.blurple
    )

    async def boat_callback(interaction):

        options = []

        for boat_name, boat_data in boats.items():

            price = boat_data["price"]

            if price == 0:

                description = "初期船"

            else:

                description = f"{price}G"

            options.append(

                discord.SelectOption(
                    label=boat_name,
                    description=description
                )

            )

        select = Select(

            placeholder="購入する船を選択",
            options=options

        )

        async def select_callback(select_interaction):

            user_id = str(
                select_interaction.user.id
            )

            if user_id not in players:

                players[user_id] = (
                    create_player_data()
                )

            player = players[user_id]

            boat_name = select.values[0]

            if player["boat"] == boat_name:

                await select_interaction.response.send_message(
                    "🚢 すでに所持しています。",
                    ephemeral=True
                )

                return

            boat_data = boats[boat_name]

            price = boat_data["price"]

            if player["money"] < price:

                await select_interaction.response.send_message(
                    "💰 Gが足りない...",
                    ephemeral=True
                )

                return

            player["money"] -= price

            player["boat"] = boat_name

            save_players()

            unlocked_area = (
                boat_data["areas"][-1]
            )

            await select_interaction.response.send_message(

                f"🚢 {boat_name} を購入！\n\n"
                f"🌊 {unlocked_area} "
                f"へ行けるようになった！",

                ephemeral=True

            )

        select.callback = select_callback

        view = View()

        view.add_item(select)

        await interaction.response.send_message(

            "🚢 船ショップ",
            view=view,
            ephemeral=True

        )

    boat_button.callback = boat_callback

    # =========================
    # 🎣 竿ショップボタン
    # =========================

    rod_button = Button(
        label="🎣 竿ショップ",
        style=discord.ButtonStyle.green
    )

    async def rod_callback(interaction):

        options = []

        for rod_name, rod_data in rods.items():

            price = rod_data["price"]

            if price == 0:

                description = "初期装備"

            else:

                description = f"{price}G"

            options.append(

                discord.SelectOption(
                    label=rod_name,
                    description=description
                )

            )

        select = Select(

            placeholder="購入する竿を選択",
            options=options

        )

        async def select_callback(select_interaction):

            user_id = str(
                select_interaction.user.id
            )

            if user_id not in players:

                players[user_id] = (
                    create_player_data()
                )

            player = players[user_id]

            rod_name = select.values[0]

            if player["rod"] == rod_name:

                await select_interaction.response.send_message(
                    "🎣 すでに装備しています。",
                    ephemeral=True
                )

                return

            rod_data = rods[rod_name]

            price = rod_data["price"]

            if player["money"] < price:

                await select_interaction.response.send_message(
                    "💰 Gが足りない...",
                    ephemeral=True
                )

                return

            player["money"] -= price

            player["rod"] = rod_name

            save_players()

            await select_interaction.response.send_message(

                f"🎣 {rod_name} を購入した！",

                ephemeral=True

            )

        select.callback = select_callback

        view = View()

        view.add_item(select)

        await interaction.response.send_message(

            "🎣 竿ショップ",
            view=view,
            ephemeral=True

        )

    rod_button.callback = rod_callback

    # =========================
    # 🪑 家具ショップボタン
    # =========================

    furniture_button = Button(
        label="🪑 家具ショップ",
        style=discord.ButtonStyle.gray
    )

    async def furniture_callback(interaction):

        options = []

        # ベッド
        for bed_name, bed_data in beds.items():

            heal = bed_data["heal"]

            price = bed_data["price"]

            if heal == "full":

                heal_text = "全回復"

            else:

                heal_text = f"HP+{heal}"

            options.append(

                discord.SelectOption(
                    label=bed_name,
                    description=f"{price}G / {heal_text}"
                )

            )

        # キッチン
        for kitchen_name, kitchen_data in kitchens.items():

            effect = kitchen_data["effect"]

            price = kitchen_data["price"]

            options.append(

                discord.SelectOption(
                    label=kitchen_name,
                    description=f"{price}G / {effect}"
                )

            )

        select = Select(

            placeholder="購入する家具を選択",
            options=options

        )

        async def select_callback(select_interaction):

            user_id = str(
                select_interaction.user.id
            )

            if user_id not in players:

                players[user_id] = (
                    create_player_data()
                )

            player = players[user_id]

            item_name = select.values[0]

            # =========================
            # ベッド購入
            # =========================

            if item_name in beds:

                if player["bed"] == item_name:

                    await select_interaction.response.send_message(
                        "🛏️ すでに使用中です。",
                        ephemeral=True
                    )

                    return

                price = beds[item_name]["price"]

                if player["money"] < price:

                    await select_interaction.response.send_message(
                        "💰 Gが足りない...",
                        ephemeral=True
                    )

                    return

                player["money"] -= price

                player["bed"] = item_name

                save_players()

                await select_interaction.response.send_message(

                    f"🛏️ {item_name} を購入！",

                    ephemeral=True

                )

            # =========================
            # キッチン購入
            # =========================

            elif item_name in kitchens:

                if player["kitchen"] == item_name:

                    await select_interaction.response.send_message(
                        "🍳 すでに使用中です。",
                        ephemeral=True
                    )

                    return

                price = kitchens[item_name]["price"]

                if player["money"] < price:

                    await select_interaction.response.send_message(
                        "💰 Gが足りない...",
                        ephemeral=True
                    )

                    return

                player["money"] -= price

                player["kitchen"] = item_name

                save_players()

                await select_interaction.response.send_message(

                    f"🍳 {item_name} を購入！",

                    ephemeral=True

                )

        select.callback = select_callback

        view = View()

        view.add_item(select)

        await interaction.response.send_message(

            "🪑 家具ショップ",
            view=view,
            ephemeral=True

        )

    furniture_button.callback = furniture_callback

    # =========================
    # 🍖 フードショップボタン
    # =========================

    food_button = Button(
        label="🍴 フードショップ",
        style=discord.ButtonStyle.red
    )

    async def food_callback(interaction):

        options = []

        for food_name, food_data in foods.items():

            price = food_data["price"]

            heal = food_data["heal"]

            options.append(

                discord.SelectOption(
                    label=food_name,
                    description=f"{price}G / HP+{heal}"
                )

            )

        select = Select(

            placeholder="購入する料理を選択",
            options=options

        )

        async def select_callback(select_interaction):

            user_id = str(
                select_interaction.user.id
            )

            if user_id not in players:

                players[user_id] = (
                    create_player_data()
                )

            player = players[user_id]

            food_name = select.values[0]

            food_data = foods[food_name]

            price = food_data["price"]

            if player["money"] < price:

                await select_interaction.response.send_message(
                    "💰 Gが足りない...",
                    ephemeral=True
                )

                return

            player["money"] -= price

            if "inventory" not in player:
                player["inventory"] = []

            save_players()

            await select_interaction.response.send_message(

                f"🍴 {food_name} を購入！",

                ephemeral=True

            )

        select.callback = select_callback

        view = View()

        view.add_item(select)

        await interaction.response.send_message(

            "🍴 フードショップ",
            view=view,
            ephemeral=True

        )

    food_button.callback = food_callback

    # =========================
    # View
    # =========================

    view = View()

    view.add_item(boat_button)
    view.add_item(rod_button)
    view.add_item(furniture_button)
    view.add_item(food_button)

    await ctx.send(
        "🛒 ショップ",
        view=view
    )
    
@bot.command()
async def dex(ctx):

    user_id = str(ctx.author.id)

    if user_id not in players:
        players[user_id] = create_player_data()

    player = players[user_id]

    text = f"📖 {ctx.author.display_name} の図鑑\n\n"

    for area_name, fish_list in fish_areas.items():

        total_fish = len(fish_list)

        discovered = 0

        for fish_data in fish_list:

            if fish_data["name"] in player["dex"]:
                discovered += 1

        text += f"🌊 {area_name} : {discovered} / {total_fish}\n"

    await ctx.send(text)

@bot.command()
async def home(ctx):

    user_id = str(ctx.author.id)

    if user_id not in players:
        players[user_id] = create_player_data()

    player = players[user_id]

    # =========================
    # 💤 休むボタン
    # =========================

    sleep_button = Button(
        label="💤 休む",
        style=discord.ButtonStyle.green
    )

    async def sleep_callback(interaction):

        user_id = str(interaction.user.id)

        player = players[user_id]

        current_time = time.time()

        if user_id in sleep_cooldowns:

            remaining = 600 - (
                current_time - sleep_cooldowns[user_id]
            )

            if remaining > 0:

                minutes = int(remaining // 60)

                seconds = int(remaining % 60)

                await interaction.response.send_message(

                    f"🛏️ まだ眠れない...\n"
                    f"⏳ あと {minutes}分 {seconds}秒",

                    ephemeral=True

                )

                return

        bed_name = player["bed"]

        heal_amount = beds[bed_name]["heal"]

        if heal_amount == "full":

            player["hp"] = player["max_hp"]

            heal_text = "❤️ HPが全回復した！"

        else:

            player["hp"] += heal_amount

            if player["hp"] > player["max_hp"]:

                player["hp"] = player["max_hp"]

            heal_text = f"❤️ HP +{heal_amount}"

        sleep_cooldowns[user_id] = time.time()

        save_players()

        await interaction.response.send_message(

            f"🏠 家で休んだ！\n"
            f"🛏️ {bed_name}\n"
            f"{heal_text}\n\n"
            f"❤️ HP: {player['hp']}/{player['max_hp']}",

            ephemeral=True
        )

    sleep_button.callback = sleep_callback

    # =========================
    # 🍴 食事ボタン
    # =========================

    eat_button = Button(
        label="🍴 食事",
        style=discord.ButtonStyle.red
    )

    async def eat_callback(interaction):

        user_id = str(interaction.user.id)

        player = players[user_id]

        inventory_list = player["inventory"]

        food_items = []

        for item in inventory_list:

            if item in foods:
                food_items.append(item)

        if len(food_items) == 0:

            await interaction.response.send_message(
                "🍴 食べ物を持っていません。",
                ephemeral=True
            )

            return

        unique_foods = []

        for food in food_items:

            if food not in unique_foods:

                unique_foods.append(food)

        options = []

        for food_name in unique_foods:

            heal = foods[food_name]["heal"]

            options.append(

                discord.SelectOption(
                    label=food_name,
                    description=f"HP+{heal}"
                )

            )

        select = Select(
            placeholder="食べる料理を選択",
            options=options
        )

        async def select_callback(select_interaction):

            selected_food = select.values[0]

            heal_amount = foods[selected_food]["heal"]

            kitchen_name = player.get(
                "kitchen",
                "なし"
            )

            heal_bonus = 0

            if kitchen_name == "小さなコンロ":
                heal_bonus = 0.05

            elif kitchen_name == "漁師の台所":
                heal_bonus = 0.15

            heal_amount = int(
                heal_amount * (1 + heal_bonus)
            )

            player["inventory"].remove(
                selected_food
            )

            player["hp"] += heal_amount

            if player["hp"] > player["max_hp"]:
                player["hp"] = player["max_hp"]

            save_players()

            await select_interaction.response.send_message(

                f"🍴 {selected_food} を食べた！\n"
                f"❤️ HP +{heal_amount}\n\n"
                f"❤️ HP: "
                f"{player['hp']}/"
                f"{player['max_hp']}",

                ephemeral=True
            )

        select.callback = select_callback

        view = View()

        view.add_item(select)

        await interaction.response.send_message(

            "🍴 食べる料理を選んでください",
            view=view,
            ephemeral=True

        )

    eat_button.callback = eat_callback

    # =========================
    # 🪑 家具ボタン
    # =========================

    furniture_button = Button(
        label="🪑 家具",
        style=discord.ButtonStyle.gray
    )

    async def furniture_callback(interaction):

        user_id = str(interaction.user.id)

        player = players[user_id]

        kitchen_name = player.get(
            "kitchen",
            "なし"
        )

        await interaction.response.send_message(

            f"🪑 家具一覧\n\n"
            f"🛏️ ベッド: {player['bed']}\n"
            f"🍳 キッチン: {kitchen_name}",

            ephemeral=True
        )

    furniture_button.callback = furniture_callback

    # =========================
    # 🎒 持ち物ボタン
    # =========================

    inventory_button = Button(
        label="🎒 持ち物",
        style=discord.ButtonStyle.blurple
    )

    async def inventory_callback(interaction):

        user_id = str(interaction.user.id)

        player = players[user_id]

        inventory_list = player["inventory"]

        item_counts = {}

        for item in inventory_list:

            if item not in item_counts:
                item_counts[item] = 0

            item_counts[item] += 1

        text = "🎒 持ち物\n\n"

        if len(item_counts) == 0:

            text += "なし\n"

        else:

            for item_name, count in item_counts.items():

                text += f"🍴 {item_name} x{count}\n"

        text += (
            f"\n💎 深海結晶: "
            f"{player.get('gacha_stone', 0)}個"
        )

        await interaction.response.send_message(
            text,
            ephemeral=True
        )

    inventory_button.callback = inventory_callback

    # =========================
    # ⚡ 遺物ボタン
    # =========================

    artifact_button = Button(
        label="⚡ 遺物",
        style=discord.ButtonStyle.secondary
    )

    async def artifact_callback(interaction):

        user_id = str(interaction.user.id)

        player = players[user_id]

        if len(player.get("artifacts", [])) == 0:

            await interaction.response.send_message(
                "🌌 遺物を持っていません。",
                ephemeral=True
            )

            return

        equipped = player.get(
            "artifact_equipped",
            []
        )

        text = "⚡ 装備中の遺物\n\n"

        if len(equipped) == 0:

            text += "なし\n\n"

        else:

            for artifact_name in equipped:

                effect = artifacts[
                    artifact_name
                ]["effect"]

                text += (
                    f"🌌 {artifact_name}\n"
                    f"📜 {effect}\n\n"
                )

        options = []

        unique_artifacts = []

        for artifact_name in player["artifacts"]:

            if artifact_name not in unique_artifacts:

                unique_artifacts.append(
                    artifact_name
                )

        for artifact_name in unique_artifacts:

            options.append(

                discord.SelectOption(
                    label=artifact_name
                )

            )

        select = Select(

            placeholder="装備する遺物を選択",
            options=options

        )

        async def select_callback(select_interaction):

            selected = select.values[0]

            equipped = player.get(
                "artifact_equipped",
                []
            )

            if selected in equipped:

                equipped.remove(selected)

                save_players()

                await select_interaction.response.send_message(

                    f"🗑️ {selected} を外した！",

                    ephemeral=True
                )

                return

            if len(equipped) >= 3:

                await select_interaction.response.send_message(

                    "⚠️ 遺物は3個まで装備できます。",

                    ephemeral=True
                )

                return

            equipped.append(selected)

            player["artifact_equipped"] = equipped

            save_players()

            await select_interaction.response.send_message(

                f"⚡ {selected} を装備した！",

                ephemeral=True
            )

        select.callback = select_callback

        view = View()

        view.add_item(select)

        await interaction.response.send_message(

            text,
            view=view,
            ephemeral=True

        )

    artifact_button.callback = artifact_callback

    # =========================
    # View
    # =========================

    view = View()

    view.add_item(sleep_button)
    view.add_item(eat_button)
    view.add_item(furniture_button)
    view.add_item(inventory_button)
    view.add_item(artifact_button)

    await ctx.send(
        "🏠 自宅",
        view=view
    )




@bot.command()
async def gacha(ctx):
    await ctx.send(
    f"💎 深海結晶: {player['gacha_stone']}個\n"
    "🎰 ガチャ1回: 5個"
)

    user_id = str(ctx.author.id)

    if user_id not in players:
        players[user_id] = create_player_data()

    player = players[user_id]

    if player["gacha_stone"] < 5:

        await ctx.send(
            "💎 深海結晶が足りない...\n"
            "必要: 5個"
        )
        return

    player["gacha_stone"] -= 5

    roll = random.uniform(0, 100)

    current = 0

    selected_rarity = "N"

    for rarity, chance in artifact_rarities.items():

        current += chance

        if roll <= current:

            selected_rarity = rarity

            break

    possible_artifacts = []

    for artifact_name, artifact_data in artifacts.items():

        if artifact_data["rarity"] == selected_rarity:

            possible_artifacts.append(
                artifact_name
            )

    artifact_name = random.choice(
        possible_artifacts
    )

    if "artifacts" not in player:
        player["artifacts"] = []
    
    player["artifacts"].append(
        artifact_name
    )

    rarity_icons = {

        "N": "⚪",
        "R": "🔵",
        "SR": "🟣",
        "SSR": "🟡",
        "UR": "🔴"

    }

    rarity_icon = rarity_icons[
        selected_rarity
    ]

    save_players()

    message = await ctx.send(
    "🌊 遺物ガチャを回した…"
)

    await asyncio.sleep(1)

    if selected_rarity == "N":

        final_text = (
            f"⚪ N\n\n"
            f"📦 {artifact_name} を入手！"
        )

    elif selected_rarity == "R":

        final_text = (
            f"🔹 R\n\n"
            f"📦 {artifact_name} を入手！"
        )

    elif selected_rarity == "SR":

        final_text = (
            f"🟣 SR！！\n\n"
            f"📦 {artifact_name} を入手！"
        )

    elif selected_rarity == "SSR":

        final_text = (
            f"🌟 SSR !!!\n\n"
            f"📦 {artifact_name} を入手！"
        )

    elif selected_rarity == "UR":

        final_text = (
            f"🌈🌈🌈 UR !!!!! 🌈🌈🌈\n\n"
            f"👑 {artifact_name} を入手！！！"
        )

    await message.edit(content=final_text)
bot.run(TOKEN)