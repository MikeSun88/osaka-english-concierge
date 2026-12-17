"""Realistic sample inputs for the demo UI and tests.

These are invented-but-typical Osaka shop captions/menus (not copied from
any real shop). They exist so judges and shop owners can tap one example
and see the flow in seconds, and so the mock provider has stable fixtures.
"""

CAPTION_SAMPLES = [
    {
        "id": "takoyaki",
        "label": "🐙 Takoyaki stand",
        "japanese": "本日限定！焼きたてたこ焼き 8個 ¥600。ソースと塩、選べます🐙 "
                    "道頓堀から徒歩3分、21時まで営業中！",
    },
    {
        "id": "cafe",
        "label": "🍵 Matcha café",
        "japanese": "新メニュー🍵 濃厚抹茶プリン ¥550。手作りで毎日数量限定です。"
                    "中崎町の路地裏カフェ、Wi-Fiあります☕",
    },
    {
        "id": "ramen",
        "label": "🍜 Ramen shop",
        "japanese": "人気No.1 濃厚鶏白湯ラーメン ¥980🍜 ランチは替え玉無料！"
                    "11:00〜15:00、売り切れ次第終了です。",
    },
    {
        "id": "sweets",
        "label": "🍰 Cake shop",
        "japanese": "週末限定バスクチーズケーキ ¥650🍰 焼きたては13時から。"
                    "テイクアウトOK、予約もできます。",
    },
]

MENU_SAMPLES = [
    {
        "id": "izakaya",
        "label": "🏮 Izakaya menu",
        "menu": "たこ焼き 8個 ¥600 / お好み焼き ¥900 / 串カツ 5本 ¥750 / "
                "唐揚げ ¥680 / 枝豆 ¥380 / 抹茶ラテ ¥500 / 生ビール ¥550",
        "question": "What should I order? Is anything spicy?",
    },
    {
        "id": "cafe-menu",
        "label": "☕ Café menu",
        "menu": "抹茶プリン ¥550 / バスクチーズケーキ ¥650 / コーヒー ¥450 / "
                "ほうじ茶ラテ ¥520 / たまごサンド ¥700",
        "question": "I'm vegetarian. What can I eat here?",
    },
    {
        "id": "ramen-menu",
        "label": "🍜 Ramen menu",
        "menu": "濃厚鶏白湯ラーメン ¥980 / 辛味噌ラーメン ¥1,050 / 餃子 6個 ¥420 / "
                "替え玉 ¥150 / ライス ¥200",
        "question": "What is the most popular dish, and is it spicy?",
    },
]
