# An Ordinary Life: China, 800 AD

Three short explainer films about ordinary people in Tang China. Everything here is generated from code: the 3D scenes, graphics, narration, music, sound effects and mix.

| | Film | Length | Question |
|---|---|---|---|
| 1 | The City That Locked Its Streets | 5:59 | How do you tell a million people the time with a drum? |
| 2 | The Man Who Prayed for Cold | 6:22 | Why would a freezing man want colder weather? |
| 3 | Almost Nobody Died at Thirty | 5:18 | If life expectancy was about 30, why was 30 so safe? |

1920×1080, 24 fps, stereo. The finished video files are too large for this repository, so this folder holds the captions, source code and timing data.

## What is solid, and what is a guess

- **Quotes** come from the texts listed below. The English is our own translation.
- **The city** follows the surveyed plan (9,721 × 8,652 m). Houses, streets and people are reconstructions.
- **The drum relay.** The sources give the relay, the 800 dusk beats and the 3,000 dawn beats. Nobody recorded the tempo. The film says it is guessing one beat a second. The half-second reaction time is also our assumption, and sound travels at 343 m/s.
- **The charcoal seller.** The poem gives his load ("more than a thousand *jin*", about 660 kg). Kiln yield (5:1), heat content (15 and 29.5 MJ/kg), ox speed (3 km/h) and distance (25 km) are typical values. "Goods worth 100 for goods worth several thousand" is from the official chronicle.
- **Wood for the city.** Half a tonne per person per year is a low guess. The forest area assumes 4 t per hectare per year. The price-versus-cold curves show a relationship, not measured data.
- **Life expectancy.** No usable death records survive from Tang China. Film 3 uses a mortality model fitted to Sweden, 1751–59, and says so on screen. The "today" curve is illustrative.

## Sources

- *New History of the Tang*, ch. 49: [dusk and dawn drums](https://zh.wikisource.org/wiki/新唐書/卷049上)
- *Tang Code with Commentary*, art. 406: [the curfew](https://zh.wikisource.org/wiki/唐律疏議/卷第二十六)
- Shen Jiji, [*The Tale of Miss Ren*](https://zh.wikisource.org/wiki/任氏傳), 781
- Bai Juyi, [*The Old Charcoal Seller*](https://zh.wikisource.org/wiki/賣炭翁), about 809; [*Watching the Wheat Harvest*](https://zh.wikisource.org/wiki/觀刈麥), 807; 登觀音臺望城
- Su Weidao, 正月十五夜 (Lantern Festival)
- Han Yu, [*Veritable Records of Shunzong*](https://zh.wikisource.org/wiki/順宗實錄/卷二), ch. 2; [*Elegy for Twelfth Nephew*](https://zh.wikisource.org/wiki/祭十二郎文), 803
- Gurven and Kaplan, [Longevity Among Hunter-Gatherers](https://doi.org/10.1111/j.1728-4457.2007.00171.x), 2007 (mortality model)
- [UN IGME](https://childmortality.org), child mortality today

## Credits

- Figures: Tang tomb figurines from The Metropolitan Museum of Art, Open Access (CC0). Objects 65100, 49550, 54078, 49552, 62925, 62980, 48471, 62923, 62928, 44805, 42124, 49198, 56152.
- Voices: Kokoro text-to-speech. Instrument samples: the `tonejs-instrument-*` npm packages (MIT). Drum, zither, sound effects and score are synthesized in `src/audio.py`.
- Fonts: Archivo, Newsreader and a Kai-style Chinese face.

## Rebuilding

Run from `src/`. Scripts read and write folders beside `src/`; set `LIFE800` to use another location. Fonts, voice model and instrument samples are not included and go in `assets/` and `models/`.

1. `met.py`, `cut.py`: download the figurines and cut them out
2. `voice.py`, `align.py`: record the narration and time every word (results are in `timing/`; copy them to `audio/` to skip this)
3. `dump.py`, then `audio.py 1`, `2`, `3`: score, effects and mix
4. `go.sh film1 film2 film3`: render, about 2 to 4 hours on 4 CPU cores with no GPU
5. `srt.py`, then `final.py 1`, `2`, `3`: captions and final files; `page.py`: the viewing page
