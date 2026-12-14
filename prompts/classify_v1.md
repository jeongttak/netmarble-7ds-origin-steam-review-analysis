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

## Choosing the primary complaint (the most important rule)
1. If the reviewer just LISTS complaints in the same tone (commas, numbers, bullets, "X and Y and Z", "Pros/Cons" with plain items), the primary is the FIRST complaint listed.
2. If it is not a plain list, the primary is the complaint the reviewer STRESSES MOST by tone:
   - what comes after "but / however / 하지만 / но / pero / mas / 但是" (e.g. "cheap Genshin, but expensive gacha!" → bm)
   - what is said with exclamation marks, CAPITALS, repetition or swearing
   - the reason given for the verdict or score ("hence why it's negative", "this is why I quit")
   - something the reviewer explicitly sets aside ("never mind the bugs, ...", "不说A, B", "A就算了, B") is NOT the primary; what follows is.
3. Secondary: up to 2 other complaint types the review clearly states, in order of importance. Do not repeat the primary. Empty if none.

## Examples (labels by the human reviewer)
- "Дешёвый Геншин, но дорогой Донат!" → primary bm, secondary [clone] (what comes after "but")
- "Понравился визуальный стиль, но это всё же дефолт гача-слоп. Импакта от урона противников не ощущаешь совершенно" → primary clone, secondary [combat]
- "Aburrido, juego muy de android, movimiento toscos de los personajes, horrible" → primary content, secondary [combat] (a list: first item)
- "Muito mal otimizado, gacha ruim, next" → primary bug_perf, secondary [bm] (a list)
- "优化比鸣潮还差劲，福利还贼少，一发300钻石也是没谁了" → primary bug_perf, secondary [bm] (a list)
- "копирка геншина, с серверами проблема, переподключение через минуту, проблемы с оптимизацией фпс падает до 20" → primary clone, secondary [launch, bug_perf] (a list)
- "游戏很傻逼 像原神不如原神 数值像拿脚填的 ... 抽卡十分费劲 ... 副本难度也逆天" → primary clone, secondary [bm, balance] (a list)
- "Говнище ебанное. Неиграбельно+геншин+скука смертная абсолютно." → primary launch, secondary [clone, content]
- "НЕ УДАЛОСЬ ПОДКЛЮЧИТСЯ ЧТОБЫ ОТПРАВИТЬ ПОЛОЖИТЕЛЬНЫЙ ОТЗЫВ" → primary launch, secondary []
- "2,5 часа настоящего ада. Играешь минуту — потом пять минут сюжета. ... снова кат‑сцена." → primary ip_story, secondary []
- "а как играть" → primary ux, secondary []
- "El juego esta mal hecho, los pjs originales mas fuerte que un pecado capital ..., y gowter necesita dupe 7 para que sea util, si no tienes dupe 7 olvidate de pasarte el boss" → primary balance, secondary [ip_story]
- "Se tornou P2W, os últimos setores está impossível pra quem não gasta muito dinheiro, e eu digo MUITO" → primary bm, secondary []
- "Кароче поиграл немного и ливаю, гавнище редкостное" → primary no_info, secondary []

## Output
Return JSON only: "reason" (one short Korean sentence: what the reviewer stresses and why that is the primary), "primary" (one code), "secondary" (0-2 codes).
