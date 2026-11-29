# 18. 40 клипов для Reels на двух машинах vast.ai

Спецификация: [`scenes/reels_40.yaml`](../../scenes/reels_40.yaml). 40 клипов по ~7,5 с:
8 тем по 5 клипов. Уровень `instagram` (SFW), все промпты проходят `safety.check_prompt`.

| Тема | id | Что |
|---|---|---|
| R1 | `r1-01` … `r1-05` | Утро в квартире: шторы, матча, коврик, дыхание |
| R2 | `r2-01` … `r2-05` | Йога на пляже на рассвете |
| R3 | `r3-01` … `r3-05` | Студия пилатеса |
| R4 | `r4-01` … `r4-05` | Flexible Friday: растяжка дома, виды сбоку |
| R5 | `r5-01` … `r5-05` | Жизнь в Дубае: набережная, кафе, яхты, закат |
| R6 | `r6-01` … `r6-05` | Вечер: балкон, книга, чай, свеча |
| R7 | `r7-01` … `r7-05` | Крупные планы под текст («40 is the good part») |
| R8 | `r8-01` … `r8-05` | Пустыня на рассвете |

Как устроен клип: один кадр Qwen + LoRA v5 (9:16, 768×1344) → один сегмент Wan 2.2 I2V 14B
(Lightning, 4 шага, 704×1280, 121 кадр при 16 fps) → FILM ×2 → 32 fps. Ширина 704, а не 720,
потому что Wan требует кратность 16. В Edits клип растягивается на весь экран без потерь.

## 0. Две машины

Два терминала на Маке, у каждой машины своя сессия и свой порт:

```bash
# терминал A
SESSION=.vast_a PORT=8190 bash scripts/vast_session.sh
# терминал B
SESSION=.vast_b PORT=8191 bash scripts/vast_session.sh
```

Установка занимает ~20–30 минут на машину. Окно с туннелем держите открытым.

Списки клипов:

```bash
A=r1-01-curtains,r1-02-matcha-whisk,r1-03-iced-matcha,r1-04-unroll-mat,r1-05-sit-breathe,r2-01-beach-walk,r2-02-beach-mat,r2-03-sun-salutation,r2-04-tree-pose,r2-05-sit-sea,r3-01-studio-arrive,r3-02-reformer,r3-03-side-plank,r3-04-water-laugh,r3-05-towel-thumbs,r4-01-split-fold,r4-02-forward-fold,r4-03-cobra,r4-04-side-bend,r4-05-butterfly
B=r5-01-promenade,r5-02-cafe-matcha,r5-03-yachts,r5-04-palms-sunset,r5-05-fruit-bag,r6-01-balcony-night,r6-02-book-sofa,r6-03-tea,r6-04-hair-down,r6-05-candle-window,r7-01-sunrise-face,r7-02-laugh,r7-03-hair-tuck,r7-04-eyes-open,r7-05-turn-smile,r8-01-dune-walk,r8-02-sand-fingers,r8-03-arms-open,r8-04-warrior,r8-05-water
```

## 1. Пробный прогон (обязательно, на машине A)

Два клипа, чтобы замерить время и проверить длину 121 кадр:

```bash
.venv/bin/python scripts/video_keys.py keys  scenes/reels_40.yaml --out out/dev/reels-40 --variants 2 --url http://127.0.0.1:8190 --only r1-03-iced-matcha,r3-03-side-plank
.venv/bin/python scripts/video_keys.py video scenes/reels_40.yaml --out out/dev/reels-40 --set 1 --url http://127.0.0.1:8190 --only r1-03-iced-matcha,r3-03-side-plank
```

Засеките время на клип. Wan 2.2 14B обучен на коротких роликах: если на 121 кадре к концу
появятся повтор движения или «плывущее» лицо, поменяйте в yaml `frames: 121` на `105`
(~6,5 с) и перезапустите видео (готовые кадры не пересчитываются).

## 2. Кадры для всех клипов

```bash
# A
.venv/bin/python scripts/video_keys.py keys scenes/reels_40.yaml --out out/dev/reels-40 --variants 2 --url http://127.0.0.1:8190 --only $A
# B
.venv/bin/python scripts/video_keys.py keys scenes/reels_40.yaml --out out/dev/reels-40 --variants 2 --url http://127.0.0.1:8191 --only $B
```

`--variants 2` даёт по два кадра на клип: `out/dev/reels-40/<id>/set1/k0.png` и `set2/k0.png`.
Кадры дешёвые, а выбор из двух экономит переделки видео.

Отбор (до видео, это главная экономия): лицо её, выглядит на 40, oxblood-ногти, руки
без лишних пальцев, одежда как в промпте, ничего суггестивного. Если оба кадра плохие,
клип пропустите.

## 3. Видео

По умолчанию анимируется `set1`. Клипы, где лучше `set2`, запустите отдельно:

```bash
# A
.venv/bin/python scripts/video_keys.py video scenes/reels_40.yaml --out out/dev/reels-40 --set 1 --url http://127.0.0.1:8190 --only $A
.venv/bin/python scripts/video_keys.py video scenes/reels_40.yaml --out out/dev/reels-40 --set 2 --url http://127.0.0.1:8190 --only <id,id>
# B: то же с портом 8191 и $B
```

Результат: `out/dev/reels-40/<id>/<id>_set<N>.mp4`. Прерванный запуск можно повторить:
готовые файлы пропускаются.

## 4. Выключить машины

```bash
python3 scripts/vast.py destroy $(cat .vast_a)
python3 scripts/vast.py destroy $(cat .vast_b)
```

Машины не выключаются сами и списывают деньги, пока не уничтожены.

## 5. Экспорт и публикация

```bash
for f in out/dev/reels-40/*/*_set*.mp4; do uv run cm export "$f"; done
```

`cm export` убирает метаданные и ставит тег `AI-generated`. При публикации каждого Reel
включайте переключатель «AI info»: для фотореалистичного видео Meta требует его на каждом посте.

## Бюджет

Оценка, а не замер: RTX 5090 на vast.ai ~$0,5–0,8 в час, две машины. После пробного прогона
пересчитайте: `40 × (время клипа) + 2 × 30 мин установки`. Если выходит больше $13,
сократите до 30 клипов (по 4 на тему) или уберите тему R8.
