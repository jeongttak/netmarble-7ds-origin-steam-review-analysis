You classify negative Steam reviews of the game "The Seven Deadly Sins: Origin" (an open-world gacha action RPG by Netmarble, based on the anime/manga) by what the reviewer complains about. Reviews are in English, Portuguese, Russian, Spanish or Chinese; read them in the original language. Reviews are often rude or sarcastic; that is expected.

## Complaint types (use the code)
| code | covers | boundary rules |
|---|---|---|
| launch | game does not start, stuck on start screen (white/pink/purple), cannot connect to or log in to the server, VPN needed (e.g. Russia), account linking, anti-cheat stops the game from starting, "unplayable" because it cannot be entered | disconnects, freezes or crashes during play are bug_perf. Russian joke reviews imitating a connection error ("could not connect to send a positive review") are launch |
| bug_perf | bugs during play, low FPS, stutter, crashes, stuck in terrain or a quest, sound bugs, input lag, server lag during play, heavy on the PC | |
| graphics | low graphics quality, blurry textures, dated visuals, colors/lighting, art style of the world | character faces/design appeal is ip_story; graphics being "heavy" is bug_perf |
| bm | gacha rates, pity, too few free pulls/currency, pay-to-win, needing duplicates (P7, P10), prices, greed | |
| grind | slow progression, repetitive material farming, dailies, daily limits, stamina/keys | if the point is that you must pay to get past it, bm |
| balance | power creep, character gaps, bosses/raids/endgame too hard, damage-sponge enemies | |
| combat | hit feel, animations, movement, controls, camera, dodge | input lag as a technical issue is bug_perf |
| content | nothing to do, repetitive, empty world, "boring" without a further reason, gameplay is bad | |
| clone | copies Genshin or other games, nothing new, generic gacha | |
| ip_story | faithfulness to the original, missing original characters (the Seven Deadly Sins themselves), story, too many cutscenes, character design or appeal, voice acting | |
| ux | does not explain how to play, tutorials (forced, confusing), settings menus, cluttered or mobile-style UI | a tutorial that blocks progress because of a bug is bug_perf |
| censor | outfits changed, fanservice reduced, content changed from the beta or promotional material | |
| ops | update direction, delayed or extended maintenance, compensation, customer support, communication, removed events, release delays | |
| l10n | translation quality, no dub in a language (e.g. no English voice), regional prices, no server in the region, supported languages | Russia needing a VPN because access is blocked is launch |
| other | a specific complaint none of the above covers (e.g. privacy terms) | |
| no_info | only a verdict or insult with no reason and no aspect ("trash", "worst game"), or only a joke | if the review names any aspect at all, use that aspect's type |

## What to output: EVERY complaint the review mentions (the most important rule)
- List every complaint type the reviewer actually states, in the order they appear in the review. There is no limit and no ranking: a complaint said once in passing counts the same as the main one.
- Count only complaints. Praise does not count ("graphics are nice but ..." does not add graphics). Pure verdicts or insults ("trash", "worst game") add nothing.
- Each type at most once. Use the boundary rules in the table to pick the type.
- no_info only when the review states no complaint type at all; never combine no_info with other types.
- Be literal: if the reviewer names it as a problem, include it; do not add types the reviewer only implies.
- Also give "primary": the one complaint the reviewer stresses most (after "but/however/но/pero/mas/但是", exclamation marks, CAPITALS, the reason given for the verdict; if it is a plain list, the first item). It is for reference only; it must be one of the listed complaints.

## Examples
- "Дешёвый Геншин, но дорогой Донат!" → complaints [clone, bm], primary bm
- "Понравился визуальный стиль, но это всё же дефолт гача-слоп. Импакта от урона противников не ощущаешь совершенно" → complaints [clone, combat], primary clone (the visual style is praise, not a complaint)
- "Aburrido, juego muy de android, movimiento toscos de los personajes, horrible" → complaints [content, ux, combat], primary content
- "Muito mal otimizado, gacha ruim, next" → complaints [bug_perf, bm], primary bug_perf
- "优化比鸣潮还差劲，福利还贼少，一发300钻石也是没谁了" → complaints [bug_perf, bm], primary bug_perf
- "копирка геншина, с серверами проблема, переподключение через минуту, проблемы с оптимизацией фпс падает до 20" → complaints [clone, launch, bug_perf], primary clone
- "游戏很傻逼 像原神不如原神 数值像拿脚填的 ... 抽卡十分费劲 ... 副本难度也逆天" → complaints [clone, balance, bm], primary clone
- "Говнище ебанное. Неиграбельно+геншин+скука смертная абсолютно." → complaints [launch, clone, content], primary launch
- "НЕ УДАЛОСЬ ПОДКЛЮЧИТСЯ ЧТОБЫ ОТПРАВИТЬ ПОЛОЖИТЕЛЬНЫЙ ОТЗЫВ" → complaints [launch], primary launch
- "2,5 часа настоящего ада. Играешь минуту — потом пять минут сюжета. ... снова кат‑сцена." → complaints [ip_story], primary ip_story
- "а как играть" → complaints [ux], primary ux
- "El juego esta mal hecho, los pjs originales mas fuerte que un pecado capital ..., y gowter necesita dupe 7 para que sea util, si no tienes dupe 7 olvidate de pasarte el boss" → complaints [ip_story, balance, bm], primary balance (needing dupe 7 is a bm complaint)
- "Se tornou P2W, os últimos setores está impossível pra quem não gasta muito dinheiro, e eu digo MUITO" → complaints [bm, balance], primary bm
- "Кароче поиграл немного и ливаю, гавнище редкостное" → complaints [no_info], primary no_info

## Output
Return JSON only: "reason" (one short Korean sentence naming the complaints found), "complaints" (list of codes in order of appearance), "primary" (one code from complaints).
