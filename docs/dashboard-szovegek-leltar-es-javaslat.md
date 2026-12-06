# Dashboard-szövegek leltára és laikusbarát átírási javaslat

**Projekt:** Café Csiga dashboard **v11.2**  
**Vizsgált fájl:** `web/index.html` (a dashboard teljes látható szövegkészlete)  
**Kapcsolódó dokumentumok:** `docs/diagram-01-terrain-hoterkep.md`, `docs/diagram-02-rajzas-diagram.md`, `csiga_adatmodell_v11.md`  
**Készült:** 2026-11-28

---

## 0. Miről szól ez a dokumentum?

Ez a dokumentum két dolgot ad:

1. **Leltár:** milyen leíró, magyarázó, cím- és állapotszövegek vannak ma a dashboardon – blokkonként, szó szerinti idézettel.
2. **Javaslat:** hogyan lehet ezeket úgy átírni, hogy egy laikus (nem statisztikus, nem IT-s, nem feltétlenül jártas a vendéglátás számaiban) **néhány másodperc alatt megértse**, mit lát, jó-e vagy rossz, és mit tegyen.

A dokumentum nem UI-terv és nem kód: **szövegterv**. A végén mégis adunk megvalósítási mintát, hogy a javaslatok ne maradjanak ötletek.

A leltár a felhasználó által **látható** szövegekre koncentrál. A kódkommenteket, a belső változóneveket és a fejlesztői dokumentációt nem tekinti dashboard-szövegnek.

> **Fontos:** a dashboardon a legtöbb szám dinamikus, ezért a szó szerinti idézeteknél `{…}` helyőrzőket használunk. A mintákban szereplő konkrét összegek csak illusztrációk; a valós értékeket a dashboard tölti ki.

**Tartalomjegyzék**

- [1. Vezetői összefoglaló](#1-vezetői-összefoglaló)
- [2. A dashboard térképe](#2-a-dashboard-térképe)
- [3. A mai szövegek leltára](#3-a-mai-szövegek-leltára)
- [4. A laikusbarát szövegírás elvei](#4-a-laikusbarát-szövegírás-elvei)
- [5. Javasolt szövegek blokkonként](#5-javasolt-szövegek-blokkonként)
- [6. Dinamikus szövegek, tooltipek és állapotok](#6-dinamikus-szövegek-tooltipek-és-állapotok)
- [7. Új, ma hiányzó szövegek](#7-új-ma-hiányzó-szövegek)
- [8. Megvalósítási javaslat](#8-megvalósítási-javaslat)
- [9. Prioritás és tesztelés](#9-prioritás-és-tesztelés)
- [10. Gyors átírási táblázat (összefoglaló)](#10-gyors-átírási-táblázat-összefoglaló)
- [11. Záró gondolat](#11-záró-gondolat)

---

## 1. Vezetői összefoglaló

A dashboard jelenleg **tartalmilag erős, szövegileg viszont szakértőnek íródott**. A legtöbb kártya elmondja, *mit ábrázol*, de kevés helyen mondja el, *hogyan kell olvasni*, és csak néhány helyen, *mit érdemes tenni utána*.

A fő problémák:

- **Szakzsargon a fő szövegben:** „kosárérték”, „medián”, „Q1–Q3”, „Tukey-bajusz”, „raincloud”, „violin”, „beeswarm”, „korreláció r”, „relatív bevétel”, „bontás”, „teljes nap”, „globális küszöb”, „védőzóna”.
- **Kétféle „fizetés”:** a dashboard a vásárlási tranzakciót nevezi „fizetésnek”, miközben a hétköznapi magyarban a fizetés elsősorban munkabért jelent. Ez félreértéshez vezet.
- **Hiányzó cselekvés:** a legtöbb blokk nem mondja meg, mit kezdjen az olvasó az információval.
- **Technikai részletek a fő helyen:** „WebGL”, „data/csiga.db”, „500 Ft-os binok”, „a részleges mai nap kimarad”, „szintetikus”.
- **Következetlen elnevezések:** „Pincér-összevetés” vs. „személyzet”, „Készlet tételek” vs. „készletelem”, „Főcsoportok” vs. „kategória”.
- **Néhány helyen nincs magyarázat egyáltalán:** például a Pincér-összevetés táblánál és a Készlet-összesítés kártyáinál.
- **Az üres és hibaállapotok technikaiak:** „Nincs stock.json.”, „Betöltési hiba: …”, „WebGL hiányzik vagy hibás”.

A javaslat lényege egy **háromrétegű kártyaszöveg**:

1. **Cím = a kérdés**, amire a kártya válaszol.
2. **„Mit mutat / Hogyan olvasd”** – 1 + 2–3 rövid mondat, szakzsargon nélkül.
3. **„Mit tegyél”** – egy konkrét, végrehajtható mondat.

A statisztikai és technikai nevek nem tűnnek el, csak **lejjebb kerülnek**: egy „Részletek” lenyílóba, tooltipbe vagy szójegyzékbe. Így a laikus gyorsan megérti, a szakértő pedig megtalálja a pontosságot.

---

## 2. A dashboard térképe

A dashboardnak két fő füle van. A „dashboardok” alatt ebben a dokumentumban ezeket a **nézeteket és azok blokkjait** értjük.

| Azonosító | Fül | Blokk | A kártya valódi kérdése | Van ma magyarázat? |
|---|---|---|---|---|
| G01 | Forgalom | Összesítés | Mennyi a forgalom, és jobb vagy rosszabb, mint korábban? | KPI-címkék, de magyarázat nincs |
| G01 | Forgalom | Bevétel | Mikor mennyi pénz jött be? | Igen, rövid |
| G01 | Forgalom | Top 10 termék | Miből jön a legtöbb pénz? | Igen, rövid |
| G01 | Forgalom | Leggyengébb 10 termék | Mi hozza a legkevesebb pénzt? | Igen, rövid |
| G01 | Forgalom | Domborzati hőtérkép | Mikor van a legnagyobb forgalom? | Igen, közepes |
| G01 | Forgalom | Főcsoportok | Miből áll a bevétel? | Igen, rövid |
| G01 | Forgalom | 8 legnagyobb kategória | Mely termékkategóriák viszik a boltot? | Igen, rövid |
| G01 | Forgalom | Pincér-összevetés | Ki mennyit ad el, és mennyire hatékony? | **Nincs** |
| G01 | Forgalom | Eloszlás (F1 · F2) | Mekkora egy tipikus számla, és mennyire ingadozik a nap? | Igen, de technikai |
| G01 | Forgalom | Rajzás (F3 · F4) | Hogyan szóródnak a napok kollégánként, illetve mennyi az alkohol aránya? | Igen, de technikai |
| G01 | Forgalom | Időjárás és forgalom | Hogyan hat az időjárás a forgalomra? | Igen, de statisztikai |
| G02 | Készlet | Figyelmeztetés | Kell-e ma rendelnem? | Rövid figyelmeztetés |
| G02 | Készlet | Készlet-összesítés | Hány tétel szorul beavatkozásra? | **Nincs** |
| G02 | Készlet | Szűrők / „Mi lenne, ha” | Hogyan találom meg a problémás tételeket? | Részben |
| G02 | Készlet | Készlet tételek | Mi van a raktárban, és mi a teendő? | **Nincs** |
| G02 | Készlet | Készletszint alakulása | Hogyan fogy a kiválasztott termék? | Igen, rövid |

---

## 3. A mai szövegek leltára

Ebben a fejezetben blokkonként összegyűjtjük a **látható** szövegeket. A táblázatokban a szó szerinti idézetek dőlt betűvel szerepelnek. A „Mi a gond” oszlop nem azt jelenti, hogy a szöveg hibás – azt jelenti, hogy egy laikus olvasónak nehéz lehet.

### 3.1 Közös keret: fejléc, navigáció, szűrők, lábléc

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Böngészőfül | cím | *Café Csiga · forgalom és készlet* | Rendben van. |
| Fejléc | főcím | *Café Csiga* + *Forgalom és készlet* | Rendben van, de nem mondja meg, kinek és mire való. |
| Fejléc | jelvény | *DEMÓ ADAT* | A laikus nem feltétlenül tudja, hogy ez azt jelenti: nem valódi forgalom. |
| Fejléc | frissítés | *Frissítve: {dátum} {idő}* | Jó, de érdemes kiírni, mire vonatkozik. |
| Fejléc | gomb | *Mind csukva* / *Mind kinyitva*; tooltip: *Minden blokk összecsukása / kinyitása* | Érthető, de a „blokk” szó helyett „kártya” barátságosabb. |
| Fejléc | témakapcsoló | *Világos* / *Sötét*; tooltip: *Világos / sötét téma* | Rendben. |
| Navigáció | fülek | *G01 · Forgalom*, *G02 · Készlet* | A „G01/G02” kódok ipari hangulatot adnak, de a laikusnak zaj. Lehet megtartani másodlagosként. |
| Forgalom fül | gyors időszak | *Ma*, *7 nap*, *30 nap*, *90 nap*, *12 hó* | Rendben; a „12 hó” lehet „12 hónap”. |
| Forgalom fül | dátum | *Tól*, *Ig* | Rendben. |
| Forgalom fül | bontás | *Bontás* + *Automatikus*, *Óra*, *Nap*, *Hét*, *Hónap* | A „bontás” szakzsargon; „Időegység” vagy „Milyen bontásban?” érthetőbb. |
| Lábléc | forrás | *{attribution} · adat: {első dátum} – {utolsó dátum} · {verzió}* | Technikai; a lényeg („Az adatok eddig tartanak”) elvész. |
| Hiba | állapot | *Betöltési hiba: {technikai üzenet}* | A laikus nem tud mit kezdeni a technikai üzenettel. |

### 3.2 G01 · Forgalom

#### 3.2.1 Összesítés (KPI-k)

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Kártyacím | cím | *Összesítés* | Semmitmondó; nem mondja meg, mit összesít. |
| KPI 1 | címke | *Bevétel* | Rendben. |
| KPI 2 | címke | *Fizetések* | **Félrevezető:** munkabérre asszociál, pedig vásárlások számát jelenti. |
| KPI 3 | címke | *Átlagos kosárérték* | „Kosárérték” szakzsargon; laikus nem biztos, hogy érti. |
| KPI 4 | címke | *Eladott tétel* | „Tétel” kétértelmű; lehet „eladott termék/darab”. |
| KPI 1–4 | változás | *▲ {x}% az előző {n} naphoz* / *▼ {x}% az előző {n} naphoz* / *–* | Jó irány, de a „naphoz” nyelvtanilag és logikailag is pontatlan; „időszakhoz” kellene. |
| Kártya | összefoglaló | *{bevétel} · {fizetésszám} fizetés · {n} nap* | Tömör, de a „fizetés” itt is félrevezető. |

#### 3.2.2 Bevétel

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Kártyacím | dinamikus cím | *Bevétel – óránként* / *Bevétel – naponta* / *Bevétel – hetente (hétfőtől)* / *Bevétel – havonta* | Jó, de nem kérdés. |
| Magyarázat | bekezdés | *Egy oszlop = a kiválasztott időegység (óra/nap/hét/hónap) **összes bevétele**. A legmagasabb oszlop más színű. A satírozott oszlop a még le nem zárt mai nap.* | Alapvetően jó; a „satírozott” és a „le nem zárt” lehet egyszerűbb. |
| Összefoglaló | dinamikus | *{összeg} · csúcs: {címke} {összeg}* | Jó, de a „csúcs” lehet „legjobb időszak”. |
| Tooltip | hover | *{címke} / {összeg} / {n} fizetés* | A „fizetés” itt is félrevezető. |
| Tengely | felirat | *e = ezer Ft*, *M = millió Ft* | A rövidítések (e, M) magyarázata nem minden ábrán látható. |

#### 3.2.3 Top 10 termék (bevétel)

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Kártyacím | cím | *Top 10 termék (bevétel)* | Érthető, de angolos és nem kérdés. |
| Magyarázat | bekezdés | *A **10 legtöbb bevételt hozó termék** a kiválasztott időszakban. Minél hosszabb a sáv, annál több pénzt hozott.* | Jó; hiányzik, hogy a sáv a bevételt és nem a darabszámot mutatja. |
| Összefoglaló | dinamikus | *{termék} · {összeg}* | Jó, de nem mondja meg, mihez képest. |
| Tooltip | hover | *{db} db · {összeg}* | Jó. |
| Kiegészítés | szöveg | *Eladatlan termék az időszakban: {x} / {y}* | „Eladatlan” kissé hivatalos; lehet „Nem fogyott belőle”. |

#### 3.2.4 Leggyengébb 10 termék (bevétel)

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Kártyacím | cím | *Leggyengébb 10 termék (bevétel)* | A „leggyengébb” minősítésnek hangzik; jobb a „legkisebb bevételű”. |
| Magyarázat | bekezdés | *A **10 legkevesebb bevételt hozó termék** (amiből volt eladás). Ezeket érdemes átgondolni: kivenni, átárazni vagy jobban ajánlani.* | Tartalmilag jó, de a felsorolás lehet „Ha…, akkor…” formájú. |
| Összefoglaló | dinamikus | *{x} eladatlan · legkisebb: {termék} {összeg}* | Jó, de a „legkisebb” félreérthető. |

#### 3.2.5 Domborzati hőtérkép – átlagos bevétel / nap

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Kártyacím | cím | *Domborzati hőtérkép – átlagos bevétel / nap* | Szép metafora, de a „domborzati hőtérkép” nem hétköznapi fogalom. |
| Magyarázat | bekezdés | *Megmutatja, **melyik napon és órában mennyi a bevétel** átlagosan. Magas „domb” = erős időszak, mély „völgy” = gyenge. Ebből látszik, mikor kell több, mikor kevesebb ember.* | Ez a legjobb mai magyarázat az oldalon: konkrét, metaforikus és cselekvésre utal. |
| Alcím | technikai | *Hét napja × óra · egység: Ft/nap · időzóna: Europe/Budapest · 0–8 óra zárva* | Hasznos, de a „Europe/Budapest” és a „×” technikai zaj. |
| Nézetgombok | vezérlő | *3D domborzat*, *Sima 2D*, *Cellás* | „Cellás” szakzsargon; „Rácsos nézet” érthetőbb. |
| Jelölő | vezérlő | *Számok*; tooltip: *Csak a 2D nézetekben; keskeny celláknál ezer Ft/nap (pl. 84e = 84 000 Ft/nap)* | Jó, de a tooltip csak egeret használóknak jelenik meg. |
| Jelölő | vezérlő | *Szintvonal* | Földrajzi szakzsargon; „Magassági vonalak” kellene. |
| Csúszka | vezérlő | *Magasság* + *{x}×* | **Félrevezető:** a laikus azt hiheti, hogy az adatot változtatja, pedig csak a látványt. |
| Legördülő | vezérlő | *Paletta* + *Téma szerinti*, *Nitro mélység*, *Nitro hő*, *Viridis*, *Cividis*, *Magma*, *Terep*, *Szürke*, *Egyéni…* | „Paletta” helyett „Színek”; a palettanevek szakmaiak, de ez elfogadható a „Részletekben”. |
| Gomb | vezérlő | *Nézet vissza* | Suta; „Alapnézet” vagy „Vissza az alapnézethez”. |
| Jelmagyarázat | legenda | *0 … {csúcs} Ft/nap*, *e = ezer Ft/nap* | Jó, de az „e” magyarázata mindig látható legyen, ne csak keskeny celláknál. |
| Összefoglaló | dinamikus | *Csúcs: {nap} {óra}–{óra+1} · {összeg} Ft/nap* | Jó, de a „csúcs” lehet „legjobb időszak”. |
| Betekintő szöveg | dinamikus | *{nap} {óra}–{óra+1} óra a csúcs: átlag {összeg} Ft/nap, a nyitvatartási órák átlagának {x}×-a; a hét összesített képén {óra} és {óra} óra a két húzó sáv, a leggyengébb óra {nap} {óra}–{óra+1} ({összeg} Ft/nap).* | **Túl hosszú és sűrű egy laikusnak.** A „húzó sáv” és a „nyitvatartási órák átlagának x×-a” magyarázatot kér. |
| Üres állapot | állapot | *A kiválasztott időszakban nincs teljes nap, ezért nincs értékelhető minta – válassz hosszabb intervallumot (legalább 1 teljes hét).* | Jó, de a „teljes nap” és az „értékelhető minta” pontosításra szorul. |
| Adattábla | lenyíló cím | *Adattábla (7 × 24, Ft/nap)* | Technikai; „A teljes hét számait itt látod”. |
| Mobil tipp | szöveg | *Húzd oldalra a teljes héthez →* | Jó. |
| WebGL hiba 1 | állapot | *A domborzat nem jelent meg ebben a böngészőben (WebGL hiányzik vagy hibás). A teljes mátrix az adattáblában elérhető.* | A „WebGL” és a „mátrix” technikai. |
| WebGL hiba 2 | állapot | *Ez a böngésző vagy gép nem engedi a WebGL-t, ezért a domborzat nem jelenik meg. Az adatok a táblázatban elérhetők.* | Ugyanaz, másképp. |
| Forrás | technikai | *Adat: Café Csiga demó (szintetikus) / éles · {tól} – {ig} · {n} teljes nap · időzóna: Europe/Budapest · forrás: data/csiga.db · export: {dátum}* | Hasznos auditálni, de a laikus számára zaj. |

#### 3.2.6 Főcsoportok

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Kártyacím | cím | *Főcsoportok* | Nem mondja meg, minek a főcsoportjai. |
| Magyarázat | bekezdés | *A **bevétel megoszlása főcsoportok között**: minél nagyobb a szelet, annál nagyobb része a forgalomnak.* | Jó, de a „főcsoport” és a „megoszlás” kissé hivatalos. |
| Középső felirat | vizuális | *ÖSSZBEVÉTEL* | Jó. |
| Összefoglaló | dinamikus | *{csoport} {x}% · {csoport} {y}%* | Jó, de nem mondja meg, mit jelent. |
| Tooltip | hover | *{csoport} / {összeg} ({x}%)* | Jó. |

#### 3.2.7 8 legnagyobb kategória

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Kártyacím | cím | *8 legnagyobb kategória* | Nyelvtanilag és tartalmilag is pontosítható: „A 8 legnagyobb termékkategória”. |
| Magyarázat | bekezdés | *A **8 legnagyobb termékkategória** bevétele. Megmutatja, mi viszi a boltot (pl. kávé, sör, bor).* | Jó, ez a leglaikusabb magyarázat az oldalon. |
| Összefoglaló | dinamikus | *{kategória} · {összeg}* | Jó. |
| Tooltip | hover | *{összeg} ({x}%)* | Jó. |

#### 3.2.8 Pincér-összevetés

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Kártyacím | cím | *Pincér-összevetés* | Csak a pincéreket sugallja, pedig a személyzet több szerepet is tartalmazhat. |
| Magyarázat | – | **Nincs.** | A legnagyobb hiányosság: a táblázat számai magyarázat nélkül állnak. |
| Táblafejléc | oszlop | *Név* | Rendben. |
| Táblafejléc | oszlop | *Szerep* | Rendben, de „Munkakör” hétköznapibb. |
| Táblafejléc | oszlop | *Bevétel* | Rendben. |
| Táblafejléc | oszlop | *Fizetés* | **Félrevezető:** itt a vásárlások számát jelenti, nem munkabért. |
| Táblafejléc | oszlop | *Kosárérték* | Szakzsargon. |
| Táblafejléc | oszlop | *Tétel / fizetés* | Két szakzsargon egy helyen. |
| Összefoglaló | dinamikus | *{név} · {összeg}* | Jó, de nem mondja meg, miért ő az első. |

#### 3.2.9 Eloszlás – számlaérték és napi bevétel (F1 · F2)

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Kártyacím | cím | *Eloszlás – számlaérték és napi bevétel (F1 · F2)* | Az „eloszlás” statisztikai szó; az „F1/F2” belső kód. |
| Nézetgombok | vezérlő | *Raincloud*, *Sima violin* | **Angol szakzsargon.** Laikusnak semmit nem mond. |
| Súgó | dinamikus | *felhő + doboz (Tukey-bajusz) + pöttyök · F1 pöttyei a 500 Ft-os hisztogramból mintavételezettek (max 90/sor), F2 pöttyei a valódi napok* | **Túl technikai.** A „Tukey-bajusz”, a „hisztogram”, a „mintavételezett” és a „bin” mind magyarázatra szorul. |
| Súgó | dinamikus | *csak felhő + Q1–Q3 sáv + medián* | Q1–Q3 és medián szakzsargon. |
| F1 cím | ábracím | *F1 Számlaérték napszakonként* | Jó, de lehet kérdés. |
| F1 magyarázat | bekezdés | *Soronként egy **óra**: hány Ft-os számlák jellemzők abban az órában. A „felhő” vastagabb ott, ahol több számla van; a doboz a középső 50%, a függőleges vonal a medián.* | Alapvetően jó; a „középső 50%” és a „medián” magyarázata hiányzik. |
| F1 aria-label | akadálymentes | *Violin-diagram: a számlák értékének eloszlása óránként* | Technikai; képernyőolvasónak is érthetőbb kellene. |
| F2 cím | ábracím | *F2 Napi bevétel a hét napja szerint* | Jó. |
| F2 magyarázat | bekezdés | *Soronként a **hét egy napja**: milyen napi bevételek fordulnak elő. Széles felhő = ez a tipikus; a doboz a középső 50%, a vonal a medián. Így látszik, melyik nap erősebb és melyik ingadozik jobban.* | Jó, de a „széles felhő = ez a tipikus” félreérthető; a szélesség a szórást mutatja. |
| Összefoglaló | dinamikus | *F1 {n} számla · medián {összeg} · F2 csúcs: {nap} {összeg}* | Tömör, de a „medián” és a „csúcs” magyarázat nélkül. |
| Forrás | technikai | *F1: számlák óránként, 500 Ft-os binok (a részleges mai nap kimarad) · F2: {n} teljes nap (a részleges mai nap kimarad) · tengelyfelirat: e = ezer Ft, M = millió Ft · forrás: payments (havi export)* | **Erősen technikai.** A „bin”, a „részleges mai nap”, a „payments” és az „export” a laikusnak zaj. |
| Üres állapot | állapot | *Nincs értékelhető adat a kiválasztott időszakban.* | Jó, de nem mondja meg, mit tegyen. |
| Tooltip | hover | *{címke} {n} számla · medián {összeg} / átlag {összeg} · Q1–Q3 {összeg} – {összeg} / {érték} körül: {n} számla* | **Túl sok statisztika egy tooltipben.** |

#### 3.2.10 Rajzás – napi kosárérték és alkoholarány (F3 · F4)

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Kártyacím | cím | *Rajzás – napi kosárérték és alkoholarány (F3 · F4)* | A „rajzás” biológiai metafora, a laikus nem tudja, mit várjon. |
| Csoportosítás | vezérlő | *F3 csoportosítás* + *Pincér szerint*, *Szerep szerint*, *Együtt* | „F3” belső kód; a „szerep” lehet „munkakör”. |
| Súgó | szöveg | *pötty = egy nap · méret = aznap értékű fizetés · szín = szerep (F3) / hétvége (F4)* | Jó, de a „fizetés” itt is félrevezető. |
| F3 cím | ábracím | *F3 Napi kosárérték pincérenként* | Szakzsargon. |
| F3 magyarázat | bekezdés | *Egy pötty = egy nap (hosszú időszaknál egy hét). Jobbra = **nagyobb átlagos számla** fizetésenként. A pötty mérete a fizetések száma. A csoportosítással pincérenként, szerepenként vagy egyben is nézheted.* | Alapvetően jó, de a „fizetés” és a „kosárérték” félrevezető. |
| F3 aria-label | akadálymentes | *Rajzás-diagram: napi kosárérték pincérenként* | Technikai. |
| F4 cím | ábracím | *F4 Alkoholarány nap* | **Nyelvtani hiba:** „nap” helyett „naponként” vagy „a napok szerint”. |
| F4 magyarázat | bekezdés | *Egy pötty = egy nap. Jobbra = **a bevétel nagyobb része alkoholból jött** (0–100%). Soronként a hét egy napja; a szín megmutatja, hétköznap vagy hétvége volt.* | Jó, de a „nagyobb része” helyett „nagyobb hányada” pontosabb. |
| F4 aria-label | akadálymentes | *Rajzás-diagram: az alkoholarány a hét napjai szerint* | Technikai. |
| Összefoglaló | dinamikus | *{n} fő · napi/heti bontás · F4 átlag {x}% alkohol* | Jó, de a „bontás” és az „F4” zaj. |
| Forrás | technikai | *F3: pötty = nap / hét (62 napnál hosszabb időszak) · méret = fizetés · szín = szerep · F4: {n} teljes nap · pötty = nap · méret = napi bevétel · szín = hétvége · időszak: {tól} – {ig}* | Technikai, de hasznos a „Részletekben”. |
| Üres állapot | állapot | *Nincs adat a kiválasztott időszakban.* | Jó, de nem mondja meg, mit tegyen. |
| Hiba | állapot | *Az ábra nem jelent meg ebben a böngészőben: {technikai hiba}* | A laikus nem tud mit kezdeni a hibaüzenettel. |
| Tooltip | hover | *{címke} / {érték} {egység} / {n} {méretcímke}* | Jó szerkezet, de a mértékegységet és a viszonyítást explicitebbé kell tenni. |

#### 3.2.11 Időjárás és forgalom

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Kártyacím | cím | *Időjárás és forgalom* | Semleges; lehet kérdés. |
| Magyarázat | bekezdés | *Egy pötty = egy nap. Vízszintesen az **átlaghőmérséklet**, függőlegesen a nap bevétele a hét azonos napjának átlagához képest (100% = átlagos nap). Ha a pöttyök felfelé/lefelé tartanak, a hőmérséklet hat a forgalomra.* | Alapvetően jó, de a „relatív” és a „hat” erősebb, mint amit az adat bizonyít. |
| Összefoglaló | dinamikus | *r = {x} · esőben −{y}%* | **A legtechnikaibb összefoglaló az oldalon.** Az „r” semmit nem mond a laikusnak. |
| Részletes info | dinamikus | *Korreláció (átlaghőmérséklet 9–23 h ↔ relatív bevétel): r = {x} · esős nap (≥1 mm): {y}% ({n} nap) · száraz nap: {z}% ({n} nap) · 100% = a hét adott napjának átlaga* | Statisztikai szakzsargon; a „korreláció”, az „r”, a „relatív” és a „≥1 mm” magyarázat nélkül. |
| Elégtelen adat | állapot | *Legalább 14 teljes nap kell a kiértékeléshez ({n} van).* | Jó, de a „teljes nap” pontosításra szorul. |
| Tooltip | hover | *{dátum} / {hőmérséklet} °C · {csapadék} mm / relatív bevétel: {x}%* | Jó, de a „relatív bevétel” magyarázat nélkül. |
| Tengely | felirat | *{hőmérséklet} °C*, *{x}%* | Jó. |

### 3.3 G02 · Készlet

#### 3.3.1 Figyelmeztetés (alert)

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Figyelmeztetés | dinamikus | *Rendelni kell: {n} tétel* (ha van elfogyott: *„, elfogyott: {m}”*) + *{első 8 tétel neve} …* | Jó, de nem mondja meg, mit tegyen, és nincs „Rendelési lista” gomb. |

#### 3.3.2 Készlet-összesítés

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Kártyacím | cím | *Készlet-összesítés* | Rendben, de nem kérdés. |
| KPI 1 | címke | *Rendelni kell* | Jó, de lehet „Most rendelj”. |
| KPI 2 | címke | *Elfogyott* | Jó. |
| KPI 3 | címke | *Rendelve* | Jó, de „Úton van” barátságosabb. |
| KPI 4 | címke | *Globális küszöb* | **Szakzsargon.** „Általános rendelési szint” kellene. |
| KPI 5 | címke | *Kifogyás miatt elmaradt tétel (30 nap)* | **Nehezen érthető.** Inkább: „Elveszett eladás 30 nap alatt”. |
| Összefoglaló | dinamikus | *{n} tétel · {x} rendelni kell · {y} elfogyott* | Jó. |

#### 3.3.3 Szűrők és „Mi lenne, ha”

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Keresés | placeholder | *Keresés névre* | Rendben; „Keresés terméknévre” pontosabb. |
| Állapotszűrő | legördülő | *Minden állapot*, *RENDELNI KELL*, *ELFOGYOTT*, *RENDELVE*, *OK* | Csupa nagybetű és szakmai státusz; a laikus nem biztos, hogy érti a különbséget. |
| Kategóriaszűrő | legördülő | *Minden kategória* | Rendben. |
| Rendezés | legördülő | *Sürgősség szerint*, *Név szerint*, *Szint szerint*, *Hátralévő napok szerint* | A „szint” itt töltöttséget jelent; „Töltöttség szerint” jobb. |
| Csúszka | vezérlő | *Mi lenne, ha:* + *{x}%* | **Nem derül ki, mi történik.** Mi lenne, ha mi? |
| Megjegyzés | dinamikus | *Csak megjelenítés a böngészőben (az egyedi küszöbök maradnak), a Pi értéke: {x}%.* | Technikai; a „Pi” a szervert jelenti, a laikus nem tudja. |

#### 3.3.4 Készlet tételek

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Kártyacím | cím | *Készlet tételek* | Hivatalos; „Mi van a raktárban?” barátságosabb. |
| Magyarázat | – | **Nincs.** | A táblázat nyolc oszlopa magyarázat nélkül áll. |
| Táblafejléc | oszlop | *Készletelem* | Szakzsargon; „Termék / alapanyag”. |
| Táblafejléc | oszlop | *Kategória* | Rendben. |
| Táblafejléc | oszlop | *Szint* | Nem derül ki, minek a szintje; „Töltöttség”. |
| Táblafejléc | oszlop | *%* | Önmagában semmitmondó. |
| Táblafejléc | oszlop | *Hátralévő nap* | Jó, de „Ennyi napra elég” egyértelműbb. |
| Táblafejléc | oszlop | *Állapot* | Jó. |
| Táblafejléc | oszlop | *Küszöb* | Szakzsargon; „Rendelési szint”. |
| Táblafejléc | oszlop | *Várható szállítás* | Jó, de „Mikor érkezik” hétköznapibb. |
| Státusz | címke | *OK* | Rendben. |
| Státusz | címke | *RENDELNI KELL* | Jó, de cselekvésként „Rendelj” erősebb. |
| Státusz | címke | *RENDELVE* | Jó, de „Úton” barátságosabb. |
| Státusz | címke | *ELFOGYOTT* | Jó. |
| Küszöb | cella | *{x}% (egyedi)*, ha termékre van állítva | Az „egyedi” nem mondja meg, mihez képest. |
| Szállítás | cella | *{dátum} · {n} egys.*, ha van rendelés | Az „egys.” rövidítés; „kiszerelés” vagy „láda” kellene. |
| Összefoglaló | dinamikus | *{x} rendelni kell · {y} rendelve · {z} elfogyott · {a}/{b} látszik* | Jó, de a „látszik” szűrőre utal, nem adatminőségre. |

#### 3.3.5 Készletszint alakulása

| Hely | Típus | Mai szöveg | Mi a gond / mit jelent |
|---|---|---|---|
| Kártyacím | dinamikus | *Készletszint – {termék} ({tól} – {ig})* | Szakzsargon; „Hogyan fogy a készlet?” jobb. |
| Magyarázat | bekezdés | *A kiválasztott tétel **készletszintje az időben**. Esés = fogyás, felugrás = beérkezett szállítás (zöld pont). Ha a vonal a minimum alá megy, rendelni kell.* | Alapvetően jó; a „minimum” helyett „rendelési szint” kellene, mert a grafikonon is az van. |
| Megjegyzés | szöveg | *A dátumválasztó a Forgalom fülön ezt a grafikont is szűri. Zöld pont: szállítás.* | Jó, de a „Forgalom fülön” helyett „a fenti dátumválasztó”. |
| Grafikon felirat | vizuális | *védőzóna 9%* | **Szakzsargon.** „Biztonsági tartalék”. |
| Grafikon felirat | vizuális | *küszöb {x}%* | „Rendelési szint”. |
| Tooltip | hover | *{dátum} / {x}% · {y} ml* | Jó, de a „ml” mellé „ennyi van” kellene. |
| Összefoglaló | dinamikus | *{termék} · {x}% · {y} nap* | Jó, de a „nap” jelentése nem világos. |
| Hiányzó adat | állapot | *Nincs stock.json.* / *nincs adat* / *–* | **Technikai és rideg.** |

### 3.4 Nem szöveges, de szöveget igénylő helyek

Ezeken a helyeken ma nincs vagy alig van szöveg, pedig a laikus itt akad el:

- **KPI-kártyák tooltipjei:** nincsenek; a „Bevétel”, „Fizetések”, „Átlagos kosárérték”, „Eladott tétel” definíciója hiányzik.
- **Táblázatok oszlopfejlécei:** a Pincér-összevetésnél és a Készlet tételeknél nincs oszlopmagyarázat.
- **Legendák:** a színek jelentése néhol csak a forrás sorban van.
- **Tengelyfeliratok:** az „e” és „M” rövidítés magyarázata nem mindig látható.
- **Állapotok:** a színek és a nagybetűs státuszok jelentése nincs összefoglalva.
- **Üres állapotok:** több helyen csak „nincs adat”; nem mondják meg, mit tegyen a felhasználó.
- **Hibaállapotok:** technikai hibaüzenet a fő szövegben.
- **Nyomtatás:** a dashboard nyomtatásban minden blokkot kinyit, de nincs nyomtatási fejléc, amely elmagyarázná az ábrákat.
- **Első használat:** nincs bevezető, amely elmondaná, merre induljon a felhasználó.

---
## 4. A laikusbarát szövegírás elvei

### 4.1 A laikus három kérdése

Egy nem szakértő olvasó – legyen tulajdonos, pincér, beszerző vagy vendég – három kérdésre keresi a választ:

1. **Mi ez?** Mit mutat ez a kártya?
2. **Jó vagy rossz?** A szám sok, kevés, átlagos? Mihez képest?
3. **Mit tegyek?** Változtassak valamin, vagy csak tudomásul vegyem?

A mai szövegek többsége az első kérdésre válaszol. A másodikra csak részben, a harmadikra csak elvétve. A javasolt szövegek mindháromra válaszolnak.

### 4.2 A háromrétegű kártyaszöveg

Minden kártyánál ezt a szerkezetet javasoljuk:

```
Cím: a kérdés, amire a kártya válaszol
Egy soros összefoglaló: a legfontosabb szám + viszonyítás
„Hogyan olvasd?” (lenyitható):
   Mit mutat: 1 mondat
   Hogyan olvasd: 2–3 rövid mondat
   Mit tegyél: 1 konkrét mondat
   Részletek: technikai definíciók, képlet, adatforrás
```

Miért működik?

- A **cím** azonnal eligazítja, hogy melyik kártyát kell néznie annak, aki egy adott kérdésre keres választ.
- Az **egy soros összefoglaló** a „jó vagy rossz?” kérdésre ad gyors választ, még összecsukott kártyán is.
- A **„Hogyan olvasd?”** nem terheli a felületet: csak annak nyílik ki, aki elakad.
- A **„Mit tegyél?”** teszi hasznossá a dashboardot: nem csak mutat, hanem segít dönteni.
- A **„Részletek”** megőrzi a szakmai pontosságot és az auditálhatóságot.

### 4.3 Szótár: szakzsargon → hétköznapi magyar

| Mai kifejezés | Javasolt látható szöveg | Miért |
|---|---|---|
| kosárérték | egy vásárlás átlagos értéke / átlagos számla | A „kosár” a webáruházakból ismert, de vendéglátásban nem egyértelmű. |
| fizetés (tranzakció) | vásárlás / számla / tranzakció | A „fizetés” első jelentése munkabér; félreértést okoz. |
| tétel | eladott termék / darab | A „tétel” jogi-pénzügyi mellékízt kap. |
| medián | tipikus (középső) érték | A medián nem azonos az átlaggal; a „tipikus” közelít, a „középső” pontosít. |
| átlag | átlag | Maradhat, de mindig mellé kell tenni, mihez képest. |
| Q1–Q3 | a középső 50% sávja | A kvantilisek a laikusnak nem mondanak semmit. |
| Tukey-bajusz | a szokásos tartomány | A név csak a „Részletekben” maradjon. |
| raincloud | részletes eloszlás (felhő + doboz + pontok) | Az angol ábranév a laikusnak zaj. |
| violin | eloszlás / szóródás | Ugyanaz. |
| beeswarm / rajzás | pontdiagram / napok szóródása | A „rajzás” biológiai metafora; nem segít. |
| relatív bevétel | a megszokott forgalomhoz képest | A „relatív” matematikai szó. |
| korreláció / r | együtt mozog-e a két dolog | A korreláció nem bizonyít ok-okozatot; ezt is ki kell mondani. |
| szignifikáns | (ha van) érdemi különbség | A statisztikai szignifikanciát laikusnak nem érdemes mutatni. |
| bontás | időegység / nézet | A „bontás” a riportokban szakmai, a laikusnak homályos. |
| teljes nap | lezárt nap | A „teljes” azt sugallja, hogy hiányos; a „lezárt” világos. |
| részleges mai nap | a még tartó mai nap | Ugyanaz. |
| küszöb | rendelési szint | A „küszöb” metafora; a „rendelési szint” cselekvést sugall. |
| globális küszöb | általános rendelési szint | A „globális” IT-szagú. |
| egyedi küszöb | termékre beállított rendelési szint | Pontosabb. |
| védőzóna | biztonsági tartalék | A „védőzóna” nem mondja meg, mi ellen véd. |
| szint (%) | töltöttség | A „szint” önmagában nem mondja meg, minek a szintje. |
| hátralévő nap | ennyi napra elég | Cselekvésorientált. |
| szállítás / ETA | mikor érkezik | Az „ETA” angol rövidítés. |
| egys. | kiszerelés / láda / karton | A konkrét egység a készletadattól függ. |
| demó / szintetikus | bemutató adat (nem valódi forgalom) | A „szintetikus” tudományos. |
| WebGL | 3D megjelenítés | A technológia neve a „Részletekbe” való. |
| mátrix | táblázat | A „mátrix” ijesztő. |
| bin / 500 Ft-os bin | 500 forintos sáv | A hisztogram sávja. |
| export | adatfrissítés | A felhasználót az érdekli, mikor frissült. |
| forrás: data/csiga.db | (Részletek) | A fájlútvonal nem tartozik a fő szöveghez. |
| fő | kolléga / munkatárs | A „fő” emberszám; a kontextus emberi. |
| szerep | munkakör | Hétköznapibb. |
| pincér | kolléga / munkatárs (szerepként maradhat) | A személyzet nem csak pincérekből áll. |

### 4.4 Mondatszintű szabályok

- **Max. 20 szó egy mondatban.** A dashboardot gyorsan olvassák, gyakran telefonon.
- **Aktív igék.** „A kártya megmutatja…” helyett „Nézd meg…”, „Itt látszik…”.
- **Egy bekezdés = egy gondolat.** Ne zsúfoljunk három definíciót egy mondatba.
- **Minden szám mellé viszonyítás.** „84 000 Ft” helyett „84 000 Ft, a nyitvatartási átlag másfélszerese”.
- **Konkrét példa.** „Ha a vonal a szaggatott alá kerül, rendelj.” – ne csak „figyeld a küszöböt”.
- **Ne tagadj.** „Nem elhanyagolható” helyett „fontos”.
- **Ne használj zárójelet a fő mondatban.** A zárójeles pontosítás menjen a „Részletekbe”.
- **Magyarul, ne angolul.** A technikai nevek csak másodlagosak lehetnek.
- **Egységes szóhasználat.** Egy fogalomnak egy neve legyen az egész dashboardon.
- **A státusz legyen cselekvés.** „RENDELNI KELL” helyett „Rendelj”; „RENDELVE” helyett „Úton”.
- **A hibaszöveg mondja meg, mit tegyen a felhasználó.** Ne a technikai okot tegye a középpontba.

### 4.5 Vizuális hierarchia a szövegben

Javasolt sorrend egy kártyán belül:

1. **Cím** – nagybetűs, kérdés vagy eredmény.
2. **Egy soros összefoglaló** – a fejlécben, összecsukott állapotban is látható.
3. **„Hogyan olvasd?”** – kis „?” ikon vagy lenyíló, alapból csukva.
4. **Ábra / táblázat** – a fő tartalom.
5. **„Részletek”** – technikai definíciók, forrás, módszertan, alapból csukva.

Ez a sorrend lehetővé teszi, hogy a laikus **5 másodperc alatt** megértse a lényeget, a szakértő pedig **egy kattintással** megkapja a részleteket.

---

## 5. Javasolt szövegek blokkonként

Az alábbi szövegek kész minták. A `{…}` helyőrzőket a dashboard tölti ki. Ahol több változat van, az első a rövid (fejlécbe való), a második a hosszabb (lenyílóba való).

### 5.1 Közös keret

**Fejléc**

- Cím: **Café Csiga – forgalom és készlet**
- Alcím: **Nézd meg egy pillantással, hogy megy az üzlet, és mi fogy ki hamarosan.**
- Demó jelvény: **BEMUTATÓ ADAT – nem valódi forgalom**
- Frissítés: **Utoljára frissítve: {dátum} {idő}**
- „Mind csukva” gomb: **Minden kártya becsukása** / **Minden kártya kinyitása**
- Téma: **Világos** / **Sötét**

**Navigáció**

- **Forgalom** (a „G01” kód kis méretben, halványan mellette)
- **Készlet** (a „G02” kód kis méretben, halványan mellette)

**Szűrők**

- Gyors időszak: **Ma**, **7 nap**, **30 nap**, **90 nap**, **12 hónap**
- Dátum: **Ettől**, **Eddig**
- Időegység: **Milyen bontásban?** → **Automatikus**, **Óránként**, **Naponta**, **Hetente**, **Havonta**

**Lábléc**

- **Az adatok {első dátum} és {utolsó dátum} között érhetők el. Verzió: {verzió}.**
- Második sor, halványan: **Időjárás: Open-Meteo (CC BY 4.0). Forrás: {attribution}.**

**Hiba**

- **Nem sikerült betölteni az adatokat. Ellenőrizd az internetkapcsolatot, majd frissítsd az oldalt. Ha újra hiba van, szólj a rendszergazdának.**
- „Részletek” alatt: `{technikai hibaüzenet}`

### 5.2 G01 · Összesítés

**Cím:** **Hogy megy az üzlet a kiválasztott időszakban?**

**Egy soros összefoglaló:** **{bevétel} · {vásárlások száma} vásárlás · {nap} nap · az előző {nap} naphoz képest {+x}%**

**Hogyan olvasd?**

- **Mit mutat:** A kiválasztott időszak négy legfontosabb száma egy helyen.
- **Hogyan olvasd:** A nyilak és százalékok azt mutatják, mennyivel több vagy kevesebb, mint az előző ugyanilyen hosszú időszakban. A zöld felfelé jobb, a piros lefelé rosszabb.
- **Mit tegyél:** Ha a bevétel csökken, nézd meg a „Bevétel” és a „Mikor van a legnagyobb forgalom?” kártyát, hogy mikor és hol fogyott el a forgalom.
- **Részletek:** A „vásárlás” egy fizetési tranzakció. Az „átlagos számla” a bevétel osztva a vásárlások számával.

**KPI-címkék és tooltipek**

| Mai címke | Javasolt címke | Tooltip |
|---|---|---|
| Bevétel | **Bevétel** | „A kiválasztott időszakban befolyt összeg.” |
| Fizetések | **Vásárlások** | „Hány alkalommal fizettek a kiválasztott időszakban.” |
| Átlagos kosárérték | **Átlagos számla** | „Egy vásárlás átlagos értéke: bevétel ÷ vásárlások száma.” |
| Eladott tétel | **Eladott termékek** | „Hány terméket adtak el összesen.” |

**Változás szövege**

- Mai: *▲ 8,2% az előző 30 naphoz*
- Javasolt: **8,2%-kal több, mint az előző 30 napban.**
- Ha nincs összehasonlítás: **Nincs korábbi adat az összehasonlításhoz.**

### 5.3 G01 · Bevétel

**Cím:** **Mennyi bevétel jött be, és mikor?**

**Egy soros összefoglaló:** **Összesen {összeg}. A legerősebb időszak: {címke} ({összeg}).**

**Hogyan olvasd?**

- **Mit mutat:** Oszloponként a kiválasztott időszak bevétele. A legmagasabb oszlop ki van emelve.
- **Hogyan olvasd:** Minél magasabb az oszlop, annál többet költöttek abban az órában, napban, héten vagy hónapban. A satírozott oszlop a még tartó mai nap, ezért alacsonyabb lehet a többinél.
- **Mit tegyél:** A csúcsidőszakokra tervezz több kollégát; a visszaeső időszakokra akciót vagy rövidebb nyitvatartást.
- **Részletek:** Az „e” ezer forintot, az „M” millió forintot jelent.

**Tooltip**

- Mai: *{címke} / {összeg} / {n} fizetés*
- Javasolt: **{címke} · {összeg} · {n} vásárlás**

**Üres állapot**

- **Ebben az időszakban nincs bevétel. Válassz hosszabb időszakot, vagy ellenőrizd, hogy történt-e feltöltés.**

### 5.4 G01 · Top 10 termék

**Cím:** **Miből jön a legtöbb pénz?**

**Egy soros összefoglaló:** **A legtöbbet a(z) {termék} hozza: {összeg}.**

**Hogyan olvasd?**

- **Mit mutat:** A tíz legtöbb bevételt adó termék a kiválasztott időszakban.
- **Hogyan olvasd:** A sáv hossza a bevételt mutatja, nem a darabszámot. A tooltipben a darabszám is látszik.
- **Mit tegyél:** Ezeket tartsd mindig elérhetően, és építs rájuk ajánlatot vagy kombinációt.
- **Részletek:** A bevétel a termék eladási árának és az eladott mennyiségnek a szorzata.

**Kiegészítés**

- Mai: *Eladatlan termék az időszakban: {x} / {y}*
- Javasolt: **{x} termékből nem fogyott egy darab sem ebben az időszakban (összesen {y} termék).**

### 5.5 G01 · Leggyengébb 10 termék

**Cím:** **Mely termékek hozzák a legkevesebb pénzt?**

**Egy soros összefoglaló:** **{x} termékből nem fogyott semmi. A legkevesebb bevételt a(z) {termék} adja: {összeg}.**

**Hogyan olvasd?**

- **Mit mutat:** A tíz legkisebb bevételt adó termék, amelyből legalább egy eladás volt.
- **Hogyan olvasd:** Az alacsony bevétel nem feltétlenül azt jelenti, hogy rossz termék. Lehet, hogy kevesen ismerik, drága, vagy rossz helyen van az étlapon.
- **Mit tegyél:** Három lehetőség közül válassz: vedd ki az étlapról, árazd át, vagy ajánld jobban (például pincérjavaslatként).
- **Részletek:** A lista csak azokat a termékeket tartalmazza, amelyekből volt eladás. Az eladatlanokat külön sor mutatja.

### 5.6 G01 · Domborzati hőtérkép

**Cím:** **Mikor van a legnagyobb forgalom?**

**Egy soros összefoglaló:** **A hét legjobb időszaka: {nap} {óra}–{óra+1} óra, átlagosan {összeg} Ft/nap.**

**Hogyan olvasd?**

- **Mit mutat:** A hét napjai és a napszakok szerint mutatja, átlagosan mennyi bevétel jön be egy adott órában.
- **Hogyan olvasd:** Minél magasabb és melegebb színű a „domb”, annál erősebb az az időszak. A mély „völgy” gyenge időszak. A 0–8 óra zárva van, ezért ott nincs érték.
- **Mit tegyél:** A csúcsokra tervezz több kollégát, a völgyekre kevesebbet. A két legerősebb sáv a legjobb fogódzó a műszakbeosztáshoz.
- **Részletek:** A magasság és a szín ugyanazt az értéket mutatja. A „Magasság” csúszka csak a látványt változtatja, az adatot nem. A számok a 2D nézetekben jelennek meg; a teljes 7 × 24-es táblázat a kártya alján nyitható ki.

**Betekintő szöveg (a mainál rövidebb, emberibb)**

- Mai: *{nap} {óra}–{óra+1} óra a csúcs: átlag {összeg} Ft/nap, a nyitvatartási órák átlagának {x}×-a; a hét összesített képén {óra} és {óra} óra a két húzó sáv, a leggyengébb óra {nap} {óra}–{óra+1} ({összeg} Ft/nap).*
- Javasolt: **A hét legjobb időszaka {nap} {óra}–{óra+1} óra: ilyenkor átlagosan {összeg} Ft jön be egy nap. Ez a nyitvatartási átlag {x}-szerese. A hét összesítésében {óra} és {óra} óra a két erős sáv; a leggyengébb {nap} {óra}–{óra+1} óra ({összeg} Ft).**

**Vezérlők**

| Mai | Javasolt |
|---|---|
| 3D domborzat | **3D nézet** |
| Sima 2D | **Felülnézet** |
| Cellás | **Rácsos nézet** |
| Számok | **Értékek mutatása** |
| Szintvonal | **Magassági vonalak** |
| Magasság | **Kiemelés** (tooltip: „Csak a látvány erőssége; az adatot nem változtatja.”) |
| Paletta | **Színek** |
| Nézet vissza | **Alapnézet** |

**Üres és hibaállapot**

- Üres: **Ebben az időszakban nincs elég lezárt nap az átlaghoz. Válassz legalább egy teljes hetet.**
- WebGL hiba: **Ezen a gépen nem jelenik meg a 3D ábra. Ugyanezek az adatok a kártya alján, a táblázatban elérhetők.**
- Adattábla címe: **A teljes hét számait itt látod**

### 5.7 G01 · Főcsoportok

**Cím:** **Miből áll a bevétel?**

**Egy soros összefoglaló:** **A legnagyobb rész a(z) {csoport} ({x}%), utána a(z) {csoport} ({y}%).**

**Hogyan olvasd?**

- **Mit mutat:** A bevétel megoszlása termékfőcsoportok szerint.
- **Hogyan olvasd:** Minél nagyobb egy szelet, annál nagyobb része a forgalomnak. A százalékok összege 100%.
- **Mit tegyél:** Ha egy szelet túl nagy, függsz tőle. Ha egy kisebb szelet nő, érdemes lehet rá jobban építeni.
- **Részletek:** A főcsoport a termékek legfelső szintű besorolása (például kávé, alkohol, étel).

### 5.8 G01 · 8 legnagyobb kategória

**Cím:** **Mely termékkategóriák viszik a boltot?**

**Egy soros összefoglaló:** **A legnagyobb kategória a(z) {kategória}: {összeg}.**

**Hogyan olvasd?**

- **Mit mutat:** A nyolc legnagyobb bevételt adó termékkategória.
- **Hogyan olvasd:** A sáv hossza a bevételt mutatja. A kategóriák a főcsoportoknál részletesebbek (például kávé, sör, bor).
- **Mit tegyél:** A nagy kategóriákat tartsd fókuszban; a kisebbeknél nézd meg, van-e növekedési lehetőség.
- **Részletek:** A kategória a termékek második szintű besorolása.

### 5.9 G01 · Pincér-összevetés

**Cím:** **Ki mennyit ad el, és mennyire hatékony?**

**Egy soros összefoglaló:** **A legtöbb bevételt {név} hozta: {összeg}.**

**Hogyan olvasd?**

- **Mit mutat:** Kollégánként a bevétel, a vásárlások száma és az átlagos számla.
- **Hogyan olvasd:** Az „átlagos számla” egy vásárlásra jutó összeg. A „termék / vásárlás” azt mutatja, hány terméket visznek el egy vásárláskor. A magasabb átlagos számla jobb ajánlást vagy több upsellt jelezhet.
- **Mit tegyél:** Ne csak a bevételt nézd. A különbségeket beszéljétek meg, és nézzétek meg, ki hogyan ajánl. Egyetlen számból ne minősíts senkit.
- **Részletek:** A táblázat csak átlagokat mutat, nem veszi figyelembe a műszakok hosszát és a forgalom összetételét.

**Táblafejléc**

| Mai | Javasolt |
|---|---|
| Név | **Kolléga** |
| Szerep | **Munkakör** |
| Bevétel | **Bevétel** |
| Fizetés | **Vásárlások** |
| Kosárérték | **Átlagos számla** |
| Tétel / fizetés | **Termék / vásárlás** |

### 5.10 G01 · Eloszlás (F1 · F2)

**Cím:** **Mekkora egy tipikus számla, és mennyire ingadozik a napi bevétel?**

**Egy soros összefoglaló:** **A tipikus számla {összeg}. A legjobb nap {nap}, a legkiszámíthatóbb {nap}.**

**Hogyan olvasd?**

- **Mit mutat:** F1: óránként mekkora összegeket fizetnek. F2: a hét egyes napjain mekkora a napi bevétel.
- **Hogyan olvasd:** A szélesebb „felhő” azt jelenti, hogy ott többféle összeg fordul elő. A doboz a számlák középső felét mutatja, a függőleges vonal a tipikus (középső) értéket. A pöttyök egy-egy számlát vagy napot jelölnek.
- **Mit tegyél:** Ha egy órában sok a nagy számla, oda tegyél több embert. Ha egy nap szélesen szór, ne az átlagból tervezz, hanem a gyenge napokra készülj.
- **Részletek:** A „középső 50%” a Q1–Q3 sáv. A „szokásos tartomány” a Tukey-bajusz. Az F1 számlaadatai 500 forintos sávokba vannak összevonva; a pöttyök mintavételezettek, legfeljebb 90 soronként. A mai, még tartó nap kimarad.

**Nézetgombok**

| Mai | Javasolt |
|---|---|
| Raincloud | **Részletes** (tooltip: „felhő + doboz + pontok”) |
| Sima violin | **Egyszerű** (tooltip: „felhő + sáv + középső érték”) |

**Ábracímek**

- F1: **Óránként mekkora számlákat fizetnek?**
- F2: **Melyik nap mennyire kiszámítható a bevétel?**

**Magyarázatok**

- F1: **Soronként egy óra. A szélesebb résznél több számla van. A doboz a számlák középső felét, a vonal a tipikus értéket mutatja.**
- F2: **Soronként a hét egy napja. A szélesebb felhő azt jelenti, hogy az adott napon nagyobb a különbség a jó és a gyenge napok között. A doboz a napok középső felét, a vonal a tipikus értéket mutatja.**

**Összefoglaló**

- Mai: *F1 {n} számla · medián {összeg} · F2 csúcs: {nap} {összeg}*
- Javasolt: **F1: {n} számla, a tipikus érték {összeg}. F2: a legjobb nap {nap} ({összeg}), a legkiszámíthatóbb {nap}.**

**Tooltip**

- Mai: *{címke} {n} számla · medián {összeg} / átlag {összeg} · Q1–Q3 {összeg} – {összeg} / {érték} körül: {n} számla*
- Javasolt: **{címke} · {n} számla · tipikus érték: {összeg} · a számlák középső fele: {összeg}–{összeg} · {érték} körül: {n} számla**

**Forrás**

- Mai: *F1: számlák óránként, 500 Ft-os binok (a részleges mai nap kimarad) · F2: {n} teljes nap (a részleges mai nap kimarad) · tengelyfelirat: e = ezer Ft, M = millió Ft · forrás: payments (havi export)*
- Javasolt: **F1: óránkénti számlák 500 forintos sávokban. F2: {n} lezárt nap. A mai, még tartó napot nem számoljuk. Az „e” ezer, az „M” millió forintot jelent.**

**Üres állapot**

- **Ebben az időszakban nincs elég adat az eloszláshoz. Válassz hosszabb időszakot, vagy nézd meg a többi kártyát.**

### 5.11 G01 · Rajzás (F3 · F4)

**Cím:** **Hogyan teljesítenek a kollégák napról napra, és mennyi a bevétel alkoholból?**

**Egy soros összefoglaló:** **{n} kolléga · {napi/heti} bontás · az alkohol aránya átlagosan {x}%.**

**Hogyan olvasd?**

- **Mit mutat:** F3: kollégánként a napi átlagos számla szóródása. F4: a napi bevétel mekkora része jött alkoholból.
- **Hogyan olvasd:** Egy pötty egy nap (hosszú időszaknál egy hét). F3-nál minél jobbra van, annál nagyobb az aznapi átlagos számla; a pötty mérete a vásárlások száma. F4-nél minél jobbra van, annál nagyobb része jött alkoholból; a szín a hétvégét jelöli.
- **Mit tegyél:** F3-nál a széles szórást és a kiugró napokat nézd: hol van szükség támogatásra vagy több műszakra. F4-nél a hétvégi magas arányra készülj több alkoholos készlettel.
- **Részletek:** F3-nál a csoportosítás kolléga, munkakör vagy együtt is nézhető. 62 napnál hosszabb időszaknál a pöttyök heti bontásúak. F4-nél a 0% azt jelenti, hogy aznap nem volt alkoholeladás; a 100% azt, hogy minden bevétel alkoholból jött.

**Vezérlők**

| Mai | Javasolt |
|---|---|
| F3 csoportosítás | **Csoportosítás** |
| Pincér szerint | **Kolléga szerint** |
| Szerep szerint | **Munkakör szerint** |
| Együtt | **Együtt** |
| pötty = egy nap · méret = aznap értékű fizetés · szín = szerep (F3) / hétvége (F4) | **Egy pötty = egy nap. A méret a vásárlások száma. A szín a munkakört (F3) vagy a hétvégét (F4) mutatja.** |

**Ábracímek**

- F3: **Napi átlagos számla kollégánként**
- F4: **A bevétel hány százaléka jött alkoholból?**

**Magyarázatok**

- F3: **Egy pötty egy nap. Minél jobbra van, annál nagyobb az aznapi átlagos számla. A pötty mérete a vásárlások számát mutatja. Így nemcsak az átlagot látod, hanem azt is, mennyire egyenletes a teljesítmény.**
- F4: **Egy pötty egy nap. Minél jobbra van, annál nagyobb része jött a bevételnek alkoholból. A szín mutatja, hogy hétköznap vagy hétvége volt.**

**Összefoglaló**

- Mai: *{n} fő · napi/heti bontás · F4 átlag {x}% alkohol*
- Javasolt: **{n} kolléga · {napi/heti} bontás · az alkohol aránya átlagosan {x}%.**

**Üres és hibaállapot**

- Üres: **Ebben az időszakban nincs elég adat. Válassz hosszabb időszakot.**
- Hiba: **Az ábra ezen a gépen nem jelent meg. Próbáld frissíteni az oldalt; ha nem sikerül, nézd meg a többi kártyát.**

### 5.12 G01 · Időjárás és forgalom

**Cím:** **Hogyan hat az időjárás a forgalomra?**

**Egy soros összefoglaló:** **A hőmérséklet és a forgalom kapcsolata {gyenge/közepes/erős}. Esős napokon a forgalom átlagosan {x}%-kal {nő/csökken}.**

**Hogyan olvasd?**

- **Mit mutat:** Egy pötty egy nap. Vízszintesen a napi átlaghőmérséklet, függőlegesen a bevétel a megszokott, azonos heti naphoz képest.
- **Hogyan olvasd:** A 100% egy átlagos napot jelent. A 120% azt jelenti, hogy az a nap 20%-kal jobb volt a szokásosnál. Ha a pöttyök jobbra haladva felfelé mennek, a melegebb idő jót tesz a forgalomnak. A rombusz esős napot jelöl.
- **Mit tegyél:** Ha a meleg napokon tényleg erősebb a forgalom, készülj több hidegítallal és teraszhellyel. Esős napokra pedig inkább benti kínálattal és meleg italokkal.
- **Részletek:** A kapcsolat erősségét a korreláció mutatja: 0 = nincs kapcsolat, 1 = szoros. Ez az érték iránymutató, nem bizonyíték arra, hogy az időjárás okozza a forgalmat.

**Összefoglaló**

- Mai: *r = {x} · esőben −{y}%*
- Javasolt: **A kapcsolat {gyenge/közepes/erős}. Esőben a forgalom {y}%-kal {nő/csökken}.**

**Részletes info**

- Mai: *Korreláció (átlaghőmérséklet 9–23 h ↔ relatív bevétel): r = {x} · esős nap (≥1 mm): {y}% ({n} nap) · száraz nap: {z}% ({n} nap) · 100% = a hét adott napjának átlaga*
- Javasolt: **A hőmérséklet és a forgalom együttmozgása {gyenge/közepes/erős} (r = {x}). Esős napokon a forgalom a szokásos {y}%-a, száraz napokon {z}%-a. 100% = a hét adott napjának átlaga. Esős nap: legalább 1 mm csapadék.**

**Elégtelen adat**

- Mai: *Legalább 14 teljes nap kell a kiértékeléshez ({n} van).*
- Javasolt: **Az időjárás hatásához legalább 14 lezárt nap kell. Most {n} nap van. Válassz hosszabb időszakot.**

**Tooltip**

- Mai: *{dátum} / {hőmérséklet} °C · {csapadék} mm / relatív bevétel: {x}%*
- Javasolt: **{dátum} · {hőmérséklet} °C · {csapadék} mm · a szokásoshoz képest {x}%**

### 5.13 G02 · Figyelmeztetés

**Mai:** *Rendelni kell: {n} tétel* (ha van elfogyott: *„, elfogyott: {m}”*) + *{első 8 tétel neve} …*

**Javasolt:**

- **Elfogyóban van {n} termék. Rendelj még ma.**
- Ha van elfogyott: **{m} termék már teljesen elfogyott.**
- Gomb: **Rendelési lista megnyitása** (ha van ilyen funkció), vagy **Mutasd a tételeket** (szűrő beállítása).

### 5.14 G02 · Készlet-összesítés

**Cím:** **Mi szorul beavatkozásra a készletben?**

**Egy soros összefoglaló:** **{n} termék · {x} most rendelj · {y} elfogyott.**

**Hogyan olvasd?**

- **Mit mutat:** A készlet öt legfontosabb száma: mennyit kell rendelni, mi fogyott el, mi van úton, mekkora az általános rendelési szint, és mennyi eladás maradt el.
- **Hogyan olvasd:** A „Most rendelj” azokat a termékeket mutatja, amelyek a rendelési szint alá kerültek. Az „Úton” azokat, amelyekre már van rendelés. Az „Elfogyott” azokat, amelyekből nulla van.
- **Mit tegyél:** Először a „Most rendelj” listát nézd meg, majd az „Elfogyott” tételeket. Ha sok a rendelni való, használd a keresést és a szűrőket.
- **Részletek:** Az „általános rendelési szint” az a százalék, amely alatt a rendszer rendelést javasol. Az egyes termékeknél ettől eltérő, termékre beállított szint is lehet.

**KPI-címkék**

| Mai | Javasolt | Tooltip |
|---|---|---|
| Rendelni kell | **Most rendelj** | „A rendelési szint alá csökkent termékek.” |
| Elfogyott | **Elfogyott** | „Nulla készleten lévő termékek.” |
| Rendelve | **Úton** | „Már leadott rendelés, ami még nem érkezett meg.” |
| Globális küszöb | **Általános rendelési szint** | „Ennél a töltöttségnél jelez a rendszer rendelést, ha nincs termékre szabott szint.” |
| Kifogyás miatt elmaradt tétel (30 nap) | **Elveszett eladás (30 nap)** | „Becsült összeg, amit azért nem tudtatok eladni, mert elfogyott a termék.” |

### 5.15 G02 · Szűrők és „Mi lenne, ha”

**Szűrők**

- Keresés: **Keresés terméknévre**
- Állapot: **Minden állapot**, **Rendelj**, **Elfogyott**, **Úton**, **Rendben**
- Kategória: **Minden kategória**
- Rendezés: **Sürgősség szerint**, **Név szerint**, **Töltöttség szerint**, **Ennyi napra elég**

**„Mi lenne, ha” csúszka**

- Cím: **Próbáld ki: mennyi legyen a rendelési szint?**
- Súgó: **Állítsd arrébb, és nézd meg, mely termékeknél jelezne rendelést. Ez csak a képernyőn változtat, a beállítást nem menti.**
- Megjegyzés: **A rendszerben érvényes általános szint: {x}%. A termékre beállított szintek változatlanok.**

### 5.16 G02 · Készlet tételek

**Cím:** **Mi van a raktárban, és mit kell tenni?**

**Egy soros összefoglaló:** **{x} most rendelj · {y} úton · {z} elfogyott · {a}/{b} látszik.**

**Hogyan olvasd?**

- **Mit mutat:** Termékenként a töltöttség, az ennyi napra elég készlet, az állapot és a várható szállítás.
- **Hogyan olvasd:** A csík mutatja, mennyi van a teljes mennyiséghez képest. A függőleges jel a rendelési szint. Ha a csík a jel alá kerül, rendelni kell. Az „Ennyi napra elég” a jelenlegi fogyás alapján becsült idő.
- **Mit tegyél:** A „Rendelj” státuszú tételeket nézd meg először. Ha van „Úton” tétel, ellenőrizd a várható érkezést, mielőtt újra rendelsz.
- **Részletek:** A töltöttség a jelenlegi mennyiség osztva a teljes kiszereléssel. A „rendelési szint” termékenként eltérhet. A „várható szállítás” a már leadott rendelés becsült érkezése.

**Táblafejléc**

| Mai | Javasolt |
|---|---|
| Készletelem | **Termék / alapanyag** |
| Kategória | **Kategória** |
| Szint | **Töltöttség** |
| % | **Mennyi van** |
| Hátralévő nap | **Ennyi napra elég** |
| Állapot | **Mit kell tenni** |
| Küszöb | **Rendelési szint** |
| Várható szállítás | **Mikor érkezik** |

**Státuszok**

| Mai | Javasolt | Jelentés |
|---|---|---|
| OK | **Rendben** | Van elég készlet. |
| RENDELNI KELL | **Rendelj** | A rendelési szint alatt van. |
| RENDELVE | **Úton** | Már rendeltetek, de még nem érkezett meg. |
| ELFOGYOTT | **Elfogyott** | Nulla készlet. |

**Cellák**

- Küszöb: *{x}% (egyedi)* → **{x}% (termékre beállított)**
- Szállítás: *{dátum} · {n} egys.* → **{dátum} · {n} kiszerelés**

### 5.17 G02 · Készletszint alakulása

**Cím:** **Hogyan fogy a kiválasztott termék?**

**Egy soros összefoglaló:** **{termék}: {x}% · {y} napra elég · {állapot}.**

**Hogyan olvasd?**

- **Mit mutat:** A kiválasztott termék készlete az időben.
- **Hogyan olvasd:** A lefelé tartó szakasz fogyás. A zöld pont megérkezett szállítás. A szaggatott vonal a rendelési szint; ha a készlet alá kerül, rendelni kell. A halvány sáv a biztonsági tartalék.
- **Mit tegyél:** Ha a vonal közelít a szaggatotthoz, nézd meg a várható szállítást. Ha még nincs úton, rendelj.
- **Részletek:** A grafikon a fenti dátumválasztó szerinti időszakot mutatja. A százalék a teljes kiszereléshez viszonyított mennyiség.

**Grafikonfeliratok**

| Mai | Javasolt |
|---|---|
| védőzóna 9% | **Biztonsági tartalék** |
| küszöb {x}% | **Rendelési szint: {x}%** |

**Tooltip**

- Mai: *{dátum} / {x}% · {y} ml*
- Javasolt: **{dátum} · {x}% · {y} ml van a készleten**

**Hiányzó adat**

- Mai: *Nincs stock.json.* / *nincs adat* / *–*
- Javasolt: **Ehhez a termékhez nincs készletadat. Válassz másik terméket, vagy frissítsd az oldalt.**

---

## 6. Dinamikus szövegek, tooltipek és állapotok

A dashboard szövegeinek nagy része nem statikus: a JavaScript állítja elő. Ezekre külön sablonokat érdemes adni, különben a jó statikus szöveg mellett is maradnak technikai mondatok.

### 6.1 Egységes összefoglaló-sablon

Minden kártya fejlécében a mai `bs…` mezők helyére ezt a háromrészes sémát javasoljuk:

```
{fő érték} · {viszonyítás vagy kontextus} · {mit jelent / mit tegyél}
```

Példák:

| Mai | Javasolt |
|---|---|
| *{bevétel} · {n} fizetés · {nap} nap* | **{bevétel} · {n} vásárlás · {nap} nap · az előző {nap} naphoz képest {+x}%** |
| *{összeg} · csúcs: {címke} {összeg}* | **Összesen {összeg}. A legerősebb időszak: {címke} ({összeg}).** |
| *{termék} · {összeg}* | **A legtöbbet a(z) {termék} hozza: {összeg}.** |
| *{x} eladatlan · legkisebb: {termék} {összeg}* | **{x} termékből nem fogyott semmi. A legkevesebb bevételt a(z) {termék} adja: {összeg}.** |
| *Csúcs: {nap} {óra}–{óra+1} · {összeg} Ft/nap* | **A hét legjobb időszaka: {nap} {óra}–{óra+1} óra, átlagosan {összeg} Ft/nap.** |
| *{csoport} {x}% · {csoport} {y}%* | **A bevétel legnagyobb része a(z) {csoport} ({x}%), utána a(z) {csoport} ({y}%).** |
| *{kategória} · {összeg}* | **A legnagyobb kategória a(z) {kategória}: {összeg}.** |
| *{név} · {összeg}* | **A legtöbb bevételt {név} hozta: {összeg}.** |
| *F1 {n} számla · medián {összeg} · F2 csúcs: {nap} {összeg}* | **F1: {n} számla, a tipikus érték {összeg}. F2: a legjobb nap {nap} ({összeg}).** |
| *{n} fő · napi/heti bontás · F4 átlag {x}% alkohol* | **{n} kolléga · {napi/heti} bontás · az alkohol aránya átlagosan {x}%.** |
| *r = {x} · esőben −{y}%* | **A kapcsolat {gyenge/közepes/erős}. Esőben a forgalom {y}%-kal {nő/csökken}.** |
| *{n} tétel · {x} rendelni kell · {y} elfogyott* | **{n} termék · {x} most rendelj · {y} elfogyott.** |
| *{x} rendelni kell · {y} rendelve · {z} elfogyott · {a}/{b} látszik* | **{x} most rendelj · {y} úton · {z} elfogyott · {a}/{b} látszik.** |
| *{termék} · {x}% · {y} nap* | **{termék}: {x}% · {y} napra elég · {állapot}.** |

### 6.2 Tooltip-sablonok

A tooltip akkor jó, ha **egy konkrét dolgot** magyaráz, és nem zsúfol bele öt statisztikát.

**Általános:**

```
{dátum vagy címke}
{érték} {mértékegység}
{viszonyítás: átlaghoz / csúcshoz / előző időszakhoz}
```

**Példák:**

- Bevétel: **2026. november 22. · 684 000 Ft · 142 vásárlás**
- Hőtérkép: **Péntek 20–21 óra · 83 784 Ft/nap · a hét csúcsának 100%-a**
- Top termék: **Kávé · 2,1 M Ft · 1 240 db**
- Eloszlás: **18–19 óra · 1 240 számla · tipikus érték 4 800 Ft · a számlák középső fele 2 900–7 100 Ft**
- Rajzás: **2026. november 22. · napi átlagos számla 6 200 Ft · 42 vásárlás · munkakör: pincér**
- Időjárás: **2026. november 22. · 14,2 °C · 0 mm · a szokásoshoz képest 108%**
- Készlet: **2026. november 22. · 42% · 3 200 ml van a készleten**

**Amit ne tegyünk tooltipbe:**

- Q1–Q3, medián, szórás, korreláció, p-érték – ezek a „Részletekbe” valók.
- Több egymásba ágyazott zárójel.
- Technikai fájlnevek és verziószámok.

### 6.3 Üres állapotok

Az üres állapotnak **három dolgot** kell mondania: mi hiányzik, miért, és mit tegyen a felhasználó.

| Mai | Javasolt |
|---|---|
| *Nincs értékelhető adat a kiválasztott időszakban.* | **Ebben az időszakban nincs elég adat az ábrához. Válassz hosszabb időszakot, vagy nézd meg a többi kártyát.** |
| *Nincs adat a kiválasztott időszakban.* | **Ebben az időszakban nincs adat. Próbálj hosszabb időszakot, vagy ellenőrizd, hogy megtörtént-e az adatfrissítés.** |
| *A kiválasztott időszakban nincs teljes nap, ezért nincs értékelhető minta – válassz hosszabb intervallumot (legalább 1 teljes hét).* | **Ehhez az átlaghoz legalább egy lezárt hét kell. Most nincs elég lezárt nap. Válassz legalább 7 napot.** |
| *Legalább 14 teljes nap kell a kiértékeléshez ({n} van).* | **Az időjárás hatásához legalább 14 lezárt nap kell. Most {n} nap van. Válassz hosszabb időszakot.** |
| *Nincs stock.json.* | **A készletadatok most nem érhetők el. Frissítsd az oldalt; ha nem sikerül, szólj a rendszergazdának.** |
| *nincs adat* / *–* | **Nincs adat ehhez a termékhez. Válassz másikat.** |

### 6.4 Hibaállapotok

A hibaüzenet ne a technikai okot tegye a középpontba, hanem a **teendőt**. A technikai részlet kerüljön egy lenyíló „Részletek” alá.

**Általános hiba:**

- Fő szöveg: **Nem sikerült betölteni az adatokat. Ellenőrizd az internetkapcsolatot, majd frissítsd az oldalt.**
- Második mondat: **Ha újra hiba van, szólj a rendszergazdának.**
- Részletek: `{technikai hibaüzenet}`

**3D ábra hibája:**

- **Ezen a gépen nem jelenik meg a 3D ábra. Ugyanezek az adatok a kártya alján, a táblázatban elérhetők.**
- Gomb: **Táblázat megnyitása**

**Ábra hiba:**

- **Az ábra ezen a gépen nem jelent meg. Próbáld frissíteni az oldalt; ha nem sikerül, nézd meg a többi kártyát.**
- Részletek: `{technikai hiba}`

### 6.5 Jelmagyarázatok és tengelyek

- A színek jelentése **mindig szöveggel** is szerepeljen, ne csak színnel.
- Az „e” és „M” rövidítés magyarázata **közvetlenül a tengely mellett** legyen, ne csak a forrás sorban.
- A hét napjait és az órákat **magyarul** írjuk ki: „Hétfő”, „20–21 óra”.
- A „hétvége” színkódját a legenda mondja ki: „Hétköznap / Hétvége”.
- A státuszoknál a szöveg mellett legyen ikon is (például felkiáltójel a „Rendelj” mellett), hogy színvak felhasználó is megértse.

### 6.6 Akadálymentesített szövegek

A `role="img"` és `aria-label` szövegek ma technikaiak. Ezeket is írjuk át laikusra:

| Mai aria-label | Javasolt |
|---|---|
| *Violin-diagram: a számlák értékének eloszlása óránként* | **Óránkénti számlaértékek eloszlása: minden sor egy óra, a szélesebb résznél több számla van.** |
| *Violin-diagram: a napi bevétel eloszlása a hét napjai szerint* | **Napi bevétel eloszlása a hét napjai szerint: minden sor egy nap, a szélesebb résznél nagyobb a szórás.** |
| *Rajzás-diagram: napi kosárérték pincérenként* | **Napi átlagos számla kollégánként: minden pötty egy nap, jobbra nagyobb az átlagos számla.** |
| *Rajzás-diagram: az alkoholarány a hét napjai szerint* | **Az alkohol aránya a bevételben naponta: minden pötty egy nap, jobbra nagyobb az arány.** |
| *Domborzati hőtérkép: átlagos bevétel a hét napja és órája szerint* | **Hőtérkép: átlagos bevétel a hét napja és órája szerint. A magasabb domb erősebb forgalmat jelent.** |

### 6.7 Nyomtatási szövegek

Nyomtatásban a dashboard minden kártyát kinyit, de érdemes egy rövid fejlécet adni:

- **Café Csiga – forgalmi és készletriport**
- **Időszak: {tól} – {ig}. Készült: {dátum}.**
- **A százalékok az előző ugyanilyen hosszú időszakhoz viszonyítanak.**
- **A „tipikus érték” a középső értéket jelenti, nem az átlagot.**

---

## 7. Új, ma hiányzó szövegek

### 7.1 Első használat: „Első 30 másodperc” sáv

A dashboard tetejére, a fejléc alá javasolt egy egyszer behúzható, később összecsukható sáv:

> **Ez a dashboard a kávézó forgalmát és készletét mutatja.**
> **A menüben válthatsz a „Forgalom” és a „Készlet” nézet között.**
> **Az időszakot felül állítod be. Minden kártya címe egy kérdés, amire választ ad.**
> **Ha nem értesz egy ábrát, nyisd le a „Hogyan olvasd?” részt.**
> [Értem, kezdjük]

Ez a négy mondat sokkal többet segít, mint bármelyik kártya magyarázata, mert **megadja a használat logikáját**.

### 7.2 Szójegyzék (glossary)

A fejlécben egy „?” ikon nyisson egy szójegyzéket. Tartalma:

| Fogalom | Mit jelent? |
|---|---|
| **Bevétel** | A kiválasztott időszakban befolyt összeg. |
| **Vásárlás** | Egy fizetési tranzakció. A dashboard korábban „fizetésnek” nevezte. |
| **Átlagos számla** | Bevétel osztva a vásárlások számával. |
| **Tipikus érték (medián)** | A középső érték: a számlák fele ennél kisebb, fele nagyobb. Nem ugyanaz, mint az átlag. |
| **Középső 50%** | A számlák vagy napok középső fele. A szélsőségesen kicsi és nagy értékeket nem tartalmazza. |
| **Szórás** | Mennyire szóródnak az értékek az átlag körül. Minél nagyobb, annál kiszámíthatatlanabb. |
| **Együttmozgás (korreláció)** | Két dolog együtt változik-e. Nem bizonyítja, hogy az egyik okozza a másikat. |
| **Lezárt nap** | Olyan nap, amelynek minden adata megvan. A mai nap még nem lezárt. |
| **Rendelési szint** | Az a töltöttségi szint, amely alatt rendelést javasol a rendszer. |
| **Biztonsági tartalék** | A rendelési szint alatti sáv, amely a váratlan fogyást fedi. |
| **Töltöttség** | Mennyi van a termékből a teljes kiszereléshez képest, százalékban. |
| **Ennyi napra elég** | A jelenlegi fogyás alapján becsült idő, amíg a készlet tart. |

### 7.3 Kártyánkénti „Hogyan olvasd?” panel

Javasolt egységes komponens:

```html
<details class="howto">
  <summary>Hogyan olvasd?</summary>
  <p><strong>Mit mutat:</strong> …</p>
  <p><strong>Hogyan olvasd:</strong> …</p>
  <p><strong>Mit tegyél:</strong> …</p>
  <details class="tech">
    <summary>Részletek</summary>
    <p>…</p>
  </details>
</details>
```

Miért jó?

- Alapból csukva van, nem tolja szét a felületet.
- Mobilon is működik, nem csak hoverrel.
- A „Részletek” külön szinten tartja a technikai tartalmat.
- A state megjegyezhető `localStorage`-ban, mint a mai összecsukható kártyáknál.

### 7.4 Kérdés–válasz a kártyacímekben

A címeket érdemes kérdésként vagy eredményként megfogalmazni. Példák:

| Mai cím | Javasolt cím |
|---|---|
| Összesítés | **Hogy megy az üzlet?** |
| Bevétel | **Mennyi bevétel jött be, és mikor?** |
| Top 10 termék (bevétel) | **Miből jön a legtöbb pénz?** |
| Leggyengébb 10 termék (bevétel) | **Mely termékek hozzák a legkevesebb pénzt?** |
| Domborzati hőtérkép – átlagos bevétel / nap | **Mikor van a legnagyobb forgalom?** |
| Főcsoportok | **Miből áll a bevétel?** |
| 8 legnagyobb kategória | **Mely termékkategóriák viszik a boltot?** |
| Pincér-összevetés | **Ki mennyit ad el, és mennyire hatékony?** |
| Eloszlás – számlaérték és napi bevétel (F1 · F2) | **Mekkora egy tipikus számla, és mennyire ingadozik a napi bevétel?** |
| Rajzás – napi kosárérték és alkoholarány (F3 · F4) | **Hogyan teljesítenek a kollégák, és mennyi a bevétel alkoholból?** |
| Időjárás és forgalom | **Hogyan hat az időjárás a forgalomra?** |
| Készlet-összesítés | **Mi szorul beavatkozásra a készletben?** |
| Készlet tételek | **Mi van a raktárban, és mit kell tenni?** |
| Készletszint alakulása | **Hogyan fogy a kiválasztott termék?** |

A kérdéses címek előnye, hogy a felhasználó **saját kérdésére ismer rá**, és tudja, melyik kártyát kell néznie. A „G01/G02” és „F1–F4” kódok megmaradhatnak másodlagos, halvány feliratként a szakértőknek.

---

## 8. Megvalósítási javaslat

### 8.1 Hol vannak ma a szövegek?

- **Statikus szövegek:** közvetlenül a `web/index.html` HTML részében (`.expl`, `.fig-ex`, `.ht-sub`, táblafejlécek, gombok).
- **Dinamikus szövegek:** a `<script>` részben, jellemzően `$('bs…').textContent = …` sorokban, valamint a `kpis()`, `series()`, `products()`, `terrain()`, `waiters()`, `dist()`, `swarm()`, `weather()`, `renderStock()`, `stockChart()` függvényekben.
- **Tooltipek:** `cv._hit` függvényekben és a `Swarm` core `tip.innerHTML` soraiban.
- **Hibák/üres állapotok:** szintén a fenti függvényekben, elszórva.

### 8.2 Javasolt struktúra

1. **Szövegkonstansok kiemelése.** Hozzunk létre egy `TEXTS` objektumot a script elején:

```js
const TEXTS = {
  kpi: {
    revenue: 'Bevétel',
    purchases: 'Vásárlások',
    avgBill: 'Átlagos számla',
    items: 'Eladott termékek'
  },
  help: {
    kpi: {
      what: 'A kiválasztott időszak négy legfontosabb száma egy helyen.',
      how: 'A százalékok az előző ugyanilyen hosszú időszakhoz viszonyítanak.',
      action: 'Ha a bevétel csökken, nézd meg a Bevétel és a hőtérkép kártyát.'
    }
  },
  empty: {
    sales: 'Ebben az időszakban nincs elég adat. Válassz hosszabb időszakot.'
  }
};
```

2. **Egységes „Hogyan olvasd?” komponens.** A statikus `.expl` bekezdések helyére `<details class="howto">` kerüljön, a dinamikus összefoglalók pedig a fejlécben maradjanak.

3. **A technikai sorok külön osztályba.** A `htSrc`, `distSrc`, `swarmSrc`, `wxInfo` technikai részei kerüljenek `<details class="tech">` alá. A fő felületen csak a laikus mondat maradjon.

4. **Tooltip-sablonfüggvény.** Egy `tipLine(label, value, unit, compare)` segédfüggvény egységesítse a tooltipeket.

5. **Státuszszótár.** A `PILL` és a státuszfeliratok egy helyen legyenek, hogy a „RENDELNI KELL” → „Rendelj” csere ne maradjon el egy helyen sem.

6. **Akadálymentesítés.** A `aria-label` szövegek is a `TEXTS` objektumból jöjjenek, hogy ne maradjanak technikaiak.

### 8.3 CSS és elrendezés

- A „Hogyan olvasd?” panel legyen vizuálisan másodlagos: kisebb betű, halványabb szín, ne versenyezzen az ábrával.
- A fejlécben az egy soros összefoglaló **mindig látható** legyen, összecsukott kártyán is.
- A „Részletek” legyen még halványabb, és ne nyíljon ki alapból.
- Mobilon a „Hogyan olvasd?” legyen koppintható, ne hoverfüggő.
- A státuszok mellett legyen ikon és szöveg, ne csak szín.
- A nyomtatási stílusban a „Hogyan olvasd?” és a „Részletek” is jelenjen meg, mert nyomtatásban nincs hover.

### 8.4 Bevezetési sorrend

1. **Első kör (1–2 nap):** a legzavaróbb szavak cseréje: „fizetés” → „vásárlás”, „kosárérték” → „átlagos számla”, „küszöb” → „rendelési szint”, „rajzás” → „pontdiagram”, „Alkoholarány nap” → „Alkoholarány naponta”.
2. **Második kör (2–4 nap):** a `.expl` és `.fig-ex` bekezdések átírása a 5. fejezet mintái alapján; a dinamikus összefoglalók cseréje.
3. **Harmadik kör (3–5 nap):** „Hogyan olvasd?” komponens bevezetése, szójegyzék, első használati sáv.
4. **Negyedik kör (folyamatos):** a technikai részek áthelyezése, akadálymentesített szövegek, nyomtatási fejléc.

---

## 9. Prioritás és tesztelés

### 9.1 Prioritási lista

| Prioritás | Teendő | Hatás | Munka |
|---|---|---|---|
| **P0** | „fizetés” → „vásárlás” mindenhol | Nagy félreértés megszüntetése | Kicsi |
| **P0** | „kosárérték” → „átlagos számla” | Laikus megértés | Kicsi |
| **P0** | „küszöb/globális küszöb” → „rendelési szint” | Készlet használhatóság | Kicsi |
| **P0** | „Alkoholarány nap” → „Alkoholarány naponta” | Nyelvtani hiba | Kicsi |
| **P0** | Üres/hibaállapotok átírása | Ne akadjon el a felhasználó | Kicsi |
| **P1** | `.expl` és `.fig-ex` szövegek átírása | Fő laikus élmény | Közepes |
| **P1** | Dinamikus összefoglalók átírása | Gyors megértés | Közepes |
| **P1** | Pincér-összevetés és Készlet tételek magyarázata | Két magyarázat nélküli blokk | Közepes |
| **P1** | Tooltipek egységesítése | Következetesség | Közepes |
| **P2** | „Hogyan olvasd?” komponens | Skálázható segítség | Nagyobb |
| **P2** | Szójegyzék és első használati sáv | Önálló tanulás | Nagyobb |
| **P2** | Technikai részek áthelyezése | Tisztább felület | Nagyobb |
| **P2** | Akadálymentes aria-labelek | Mindenki számára érthető | Közepes |

### 9.2 Laikus teszt: öt feladat

Adjunk a dashboardot 3–5 olyan embernek, aki nem ismeri a statisztikát és a dashboardot. Mindenki kapja ezt az öt feladatot, és mérjük az időt és a hibákat:

1. **„Melyik a hét legjobb időszaka, és mennyi a bevétel ilyenkor?”** – a hőtérkép és a bevétel kártya.
2. **„Mennyi az átlagos számla a kiválasztott időszakban?”** – az összesítés és a pincér-tábla.
3. **„Kell-e ma rendelni? Melyik termékből?”** – a készlet fül és a figyelmeztetés.
4. **„Melyik termék hozza a legkevesebb pénzt, és mit érdemes vele tenni?”** – a leggyengébb 10 termék.
5. **„Esős napon jobb vagy rosszabb a forgalom?”** – az időjárás kártya.

Siker, ha mindenki **30 másodperc alatt** megtalálja a választ, és **szakzsargon nélkül** el tudja mondani, mit lát.

### 9.3 Szövegellenőrző lista

Minden új vagy átírt szövegnél:

- [ ] A cím egy kérdés vagy eredmény, amit a kártya megválaszol.
- [ ] Az első mondat megmondja, mit mutat.
- [ ] A második mondat megmondja, hogyan kell olvasni.
- [ ] A harmadik mondat megmondja, mit tegyen a felhasználó.
- [ ] Nincs benne „kosárérték”, „medián”, „Q1–Q3”, „Tukey”, „raincloud”, „violin”, „beeswarm”, „korreláció”, „r =”, „bin”, „WebGL”, „mátrix”, „export”, „szintetikus”.
- [ ] A „fizetés” szót nem használjuk tranzakcióra.
- [ ] Minden szám mellett van mértékegység és viszonyítás.
- [ ] A státusz cselekvésként is értelmezhető.
- [ ] Az üres állapot mondja meg, mit tegyen a felhasználó.
- [ ] A hibaállapot nem technikai okkal kezdődik.
- [ ] A szöveg mobilon is elfér, és nem csak hoverrel érhető el.
- [ ] A szöveg magyar, közérthető, és egy olvasásra megérthető.

### 9.4 Mérőszámok

- **Idő az első válaszig:** mennyi idő alatt találja meg a felhasználó a választ?
- **Hibák száma:** hányan értelmezik félre a „fizetés”, „kosárérték” vagy „küszöb” szavakat?
- **Segítségkérés:** hányszor kell megnyitni a „Hogyan olvasd?” panelt?
- **Elégedettség:** 1–5 skálán „mennyire volt világos, mit lát?”
- **Visszatérés:** a készlet fülön hányszor használják a „Mi lenne, ha” csúszkát?

---

## 10. Gyors átírási táblázat (összefoglaló)

Ez a táblázat egyben „cheat sheet” a fejlesztéshez.

| Terület | Mai | Javasolt |
|---|---|---|
| KPI | Fizetések | **Vásárlások** |
| KPI | Átlagos kosárérték | **Átlagos számla** |
| KPI | Eladott tétel | **Eladott termékek** |
| KPI | ▲ x% az előző n naphoz | **x%-kal több, mint az előző n napban** |
| Táblázat | Fizetés | **Vásárlások** |
| Táblázat | Kosárérték | **Átlagos számla** |
| Táblázat | Tétel / fizetés | **Termék / vásárlás** |
| Hőtérkép | Domborzati hőtérkép | **Mikor van a legnagyobb forgalom?** (technikai név a Részletekben) |
| Hőtérkép | Cellás | **Rácsos nézet** |
| Hőtérkép | Szintvonal | **Magassági vonalak** |
| Hőtérkép | Magasság | **Kiemelés** |
| Hőtérkép | Paletta | **Színek** |
| Eloszlás | Raincloud | **Részletes** |
| Eloszlás | Sima violin | **Egyszerű** |
| Eloszlás | medián | **tipikus (középső) érték** |
| Eloszlás | Q1–Q3 | **a középső 50% sávja** |
| Eloszlás | Tukey-bajusz | **a szokásos tartomány** |
| Rajzás | Rajzás | **Pontdiagram / napok szóródása** |
| Rajzás | F3 csoportosítás | **Csoportosítás** |
| Rajzás | Pincér szerint | **Kolléga szerint** |
| Rajzás | Szerep szerint | **Munkakör szerint** |
| Rajzás | F4 Alkoholarány nap | **Alkoholarány naponta** |
| Időjárás | r = x | **A kapcsolat gyenge/közepes/erős** |
| Időjárás | relatív bevétel | **a szokásoshoz képest** |
| Időjárás | esős nap (≥1 mm) | **esős nap (legalább 1 mm csapadék)** |
| Készlet | Rendelni kell | **Most rendelj** |
| Készlet | Rendelve | **Úton** |
| Készlet | Globális küszöb | **Általános rendelési szint** |
| Készlet | Kifogyás miatt elmaradt tétel | **Elveszett eladás** |
| Készlet | Szint | **Töltöttség** |
| Készlet | Hátralévő nap | **Ennyi napra elég** |
| Készlet | Küszöb | **Rendelési szint** |
| Készlet | Várható szállítás | **Mikor érkezik** |
| Készlet | védőzóna | **Biztonsági tartalék** |
| Készlet | egys. | **kiszerelés** |
| Általános | teljes nap | **lezárt nap** |
| Általános | részleges mai nap | **a még tartó mai nap** |
| Általános | bontás | **időegység / nézet** |
| Általános | demó / szintetikus | **bemutató adat** |
| Általános | WebGL | **3D megjelenítés** |
| Általános | mátrix | **táblázat** |
| Általános | bin | **sáv** |
| Általános | export | **adatfrissítés** |
| Általános | Betöltési hiba | **Nem sikerült betölteni az adatokat. Frissítsd az oldalt.** |

---

## 11. Záró gondolat

A dashboard nem attól lesz jó, hogy minél több ábra van rajta, hanem attól, hogy a felhasználó **megérti, mit lát, és tud vele dönteni**. A jelenlegi szövegek jó alapot adnak: a hőtérkép magyarázata, a „mi viszi a boltot” és a „kivonni, átárazni vagy jobban ajánlani” mondatok már most is laikusbarátak. Ezeket a jó mintákat kell kiterjeszteni minden kártyára.

A legfontosabb három lépés:

1. **Szabaduljunk meg a félrevezető szavaktól** – főleg a „fizetés” és a „kosárérték” esetében.
2. **Minden kártya mondja meg, mit tegyen a felhasználó** – ez a legnagyobb hiányzó elem.
3. **A technikai részletek kerüljenek lejjebb** – a „Részletek” alá, a tooltipbe vagy a szójegyzékbe.

Ha ez a három megvalósul, a dashboardot egy laikus is **néhány másodperc alatt** használni tudja, a szakértő pedig nem veszít semmit a pontosságból.

---

*Készült a Café Csiga dashboard v11.2 szövegkészletének átvizsgálása alapján. A szó szerinti idézetek a `web/index.html` állapotát tükrözik; a dinamikus értékek helyőrzőkkel szerepelnek.*
