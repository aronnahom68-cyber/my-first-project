# MoneyMind: brand system

**Promise:** *How the world really works.* The business, money and wealth behind everything: who builds it, how it moves, why it lasts.
Same studio, same light as *Warren Buffett: The Man Behind the Billions* (video 1, posted).

**Lane:** business, money and wealth, and nothing outside it. Every video answers a money question.
- **Story:** the people who built fortunes and companies (Buffett, Munger, founders, dynasties).
- **Explain:** how money and business actually work (compound interest, where money comes from, how a company makes a profit).
- **Investigate:** wealth and companies behind the scenes (hidden giants, collapses, frauds, old-money families).
- **Shorts:** one money idea in 60 seconds, clipped from long-form or standalone.

## 1. The mark: "The Aperture"
A keyhole of warm light in a dark room, inside a thin gold ring with one point at the top.
- **Keyhole:** looking past the surface, getting access to how things actually work. It isn't a lock icon; it's the *light coming through*.
- **Light:** cream at the top fading to gold at the bottom. Understanding arrives as light, the same single-lamp lighting as the documentary.
- **Ring and north point:** a lens, a dial, a compass. A whole system, and a direction to explore.
- **No $, no coins, no charts, no letters:** the mark works for a founder biography, a company collapse, how inflation works or a Short on compound interest.
- **Readable small:** a solid, high-contrast shape that holds at 24 px. See `export/_avatar_size_test.png`.

Variants: primary (light on charcoal), ink on paper, cream on black. Keep clear space of half the keyhole's height. Never add glow beyond the built-in halo, never outline the keyhole, never put text inside the ring.

## 2. Colour
| Role | Name | Hex |
|---|---|---|
| Base | Charcoal | `#161513` |
| Base | Shadow | `#22201D` |
| Accent (one idea per frame) | Vintage Gold | `#C9A34E` |
| Highlight, wordmark | Pale Gold | `#E2C480` |
| Text on dark | Cream | `#EEE5D1` |
| Light mode | Paper | `#E7DCC4` |
| Text on paper | Ink | `#2C261F` |
| Warning, evidence, "wrong" | Archive Red | `#8A1E1E` |
| Secondary text | Ash | `#928A7C` |

Ratio: about 75% dark or paper, 20% cream or ink, 5% gold. Red only marks something: a strike-through, a circled line, a date.

## 3. Type
- **Playfair Display:** wordmark (caps, wide tracking), titles, the big statement.
- **Cormorant Garamond Italic:** questions, quotes, the human voice ("and what's left?").
- **Inter Display:** labels, dates, data, Shorts captions; small caps with wide tracking.
Thumbnail rule: one sans or serif block plus one italic gold phrase that carries the emotion.

## 4. Thumbnail language: three modes, one family
| Mode | For | Look |
|---|---|---|
| **Story** | Documentaries, biographies | Charcoal, one off-axis lamp, a figure or object, serif title with an italic gold last word |
| **Explain** | Quick explainers, systems | Paper, ink line diagram, bold sans question, gold italic answer-tease, a red underline |
| **Investigate** | Overlooked stories, deep dives | Charcoal, evidence under the lamp (document, map, object), red label, bold sans plus italic |

Constant across every mode: the film grain, one light source, the small Aperture bottom-left, a maximum of 3–6 words, and gold for one idea only. Different subjects swap the *object under the light*, not the brand.

## 5. Shorts vs long-form
- **Long-form:** 16:9, slow push-ins, chapter cards with a question, paper and charcoal scenes, an end question.
- **Shorts:** 9:16, the Aperture as a 0.5 s opener (light opens through the keyhole), Inter captions, one Cormorant question on screen, the same palette. Series label in tracked caps ("60-SECOND IDEA").
- **Signature motion:** light through the keyhole for opens; the ring ripple for transitions; the strike-through for "the myth vs reality".

## 6. Growth
The name can change without breaking anything: the mark, light and colours carry the identity. If MoneyMind is renamed, only the wordmark changes.

## Files (`export/`)
- `moneymind_profile_800.png` (upload) and `moneymind_profile_1600.png`
- `moneymind_banner_2560x1440.png`, plus `_banner_safezones.png`
- `thumb_story.png`, `thumb_explain.png`, `thumb_investigate.png`, `_thumbnail_modes.png`
- `shorts_cover_example.png`, `_brand_sheet.png`

To regenerate: `python3 make_avatar.py && python3 make_system.py`
