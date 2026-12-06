# Meshtastic × Mazowsze — logo mono 50×28

Zestaw wariantów znaku Meshtastic (`/Λ`) z motywami charakterystycznymi
dla Mazowsza, przygotowany w trybie **mono** (1-bit) w dokładnych wymiarach
**WIDTH: 50, HEIGHT: 28**.

Geometria bazowego znaku została przeliczona z oficjalnego SVG
(dashboard-icons, 512×512) — nogi `/Λ` w wariantach pozostają nietknięte.

## Kompozycje

| Plik | Opis |
|---|---|
| `meshtastic-mazowsze-zestaw` (340×86) | **Trzy elementy w rzędzie**: Pałac Kultury i Nauki (lewo) · znak Meshtastic (środek) · syrenka warszawska w pozycji z herbu Warszawy / znaku Wikipedia 15 (prawo) — wspólna linia podstawy, równe odstępy + podpis „MESHTASTIC MAZOWSZE" |
| `meshtastic-mazowsze-pkin-syrenka` (50×28) | **OEM boot screen**: PKiN + syrenka (bez znaku) — podpis z `USERPREFS_OEM_TEXT` (np. „Mesh Mazowsze") dopowiada kontekst |
| `meshtastic-mazowsze-lockup` (50×28) | kompakt: znak `/Λ` + mini-panorama (Varso, kościół, PKiN, blok, stadion) — mono 1-bit w wymiarach 50×28 |

Syrenka odwzorowuje klasyczną pozę: profil w lewo, szabla uniesiona
sztychem w górę-prawo, okrągła tarcza, ogon esowaty z wachlarzem płetw
(nawiązanie: herb POL Warszawa COA / znak Wikipedia 15, CC0).

## Warianty


| Plik | Opis |
|---|---|
| `meshtastic-mono` | czysty znak `/Λ` — referencja 1:1 |
| `meshtastic-mazowsze-pkin` (50×28) | znak `/Λ` + sylwetka PKiN w rozdziale nóg (wariant wpisywany) |
| `meshtastic-mazowsze-panorama` (50×28) | znak `/Λ` + panorama u stóp (wariant wpisywany) |
| `meshtastic-mazowsze-orzel` (50×28) | **Orzeł** bez korony wpisany w znak (wariant wpisywany) |
| `meshtastic-mazowsze-byk` (50×28) | **Byk / tur** wpisany w znak (wariant wpisywany) |
| `meshtastic-mazowsze-syrenka` (50×28) | **Syrenka warszawska** wpisana w znak (wariant wpisywany) |

## Formaty (dla każdego wariantu)

- `*.png` — 1-bit mono, znak **biały na czarnym** (dla e-ink/OLED: `1` = piksel znaku)
- `*-white.png` — negatyw: znak czarny na białym
- `*-black-alpha.png` / `*-white-alpha.png` — RGBA z antyaliasingiem (UI/web)
- `*.svg` — wektor, kanwa 50×28, `fill="#000"`
- `*.xbm` — bitmapa XBM (tablica C) dla firmware / wyświetlaczy mono

Kolory brandu Meshtastic (z oficjalnego SVG): tło `#67ea94`, znak `#2c2d3c`.

## Regeneracja

```bash
python3 logo/generate.py   # wymaga Pillow
```

Podgląd wszystkich wariantów (AA + 1-bit, ×8): `preview.png`.

## Uwagi

- Znak Meshtastic jest znakiem towarowym projektu Meshtastic (licencja Apache-2.0).
- Herb województwa mazowieckiego podlega ochronie prawnej — warianty z orłem/bykiem
  to twórcze interpretacje graficzne, do użytku nieoficjalnego / community.
