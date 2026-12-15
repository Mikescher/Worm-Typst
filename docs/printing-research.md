# Print-on-demand research: 8-volume hardcover print of "Worm"

Research date: 2026-12-15. Prices are what the providers' own calculators and APIs returned on that day.

Status labels:
- **[verified]**: taken directly from an official page, PDF or API response (source given).
- **[derived]**: calculated from verified numbers using a formula that matched every sample checked.
- **[unverified]**: from third-party sources, or not confirmed.

---

## 1. Summary

| | **Lulu** (casewrap hardcover) | **epubli** (Hardcover) | **BoD** (Hardcover, "Print") |
|---|---|---|---|
| Printed cover laminated on board, art on the spine | yes [verified] | yes [verified] | yes (dust jacket optional) [verified] |
| Cover upload format | 1-page PDF spread | **JPG**, at least 300 dpi | PDF [verified] |
| Spine width model | **step table in 1/16 in steps** | **linear formula** (0.0585 mm/page + 4 mm, cream paper) | own cover calculator, formula not checked [unverified] |
| Wrap (turn-in) around the board | 0.625 in = 15.875 mm per side | 11 mm per side | ? [unverified] |
| Hardcover page range | 24–800 | 36–980 (depends on format and paper) | 24–900 |
| Text-friendly trims | 6x9 in, A5, Digest, Royal, Pocket … | 12.5x19, 13.5x20.5, A5 (14.8x21), 17x24 … | 12x19, 13.5x21.5, 14.8x21, 15.5x22, 17x22 … |
| Paper | 60# cream / 60# white / 80# coated white | 80–90 g cream / 80–90 g white (+ heavier) | 90 g white / 90 g cream (+ photo papers) |
| Price, 1 copy, ~700 pp, b/w, cream | **22.51 EUR net** (6x9 or A5) + 7 % VAT | **32.17 EUR** (13.5x20.5), **32.93 EUR** (A5), **39.17 EUR** (12.5x19), VAT included | **30.76 EUR gross** (12x19 to 15.5x22) |
| Shipping to DE, 8 books | 12.84 (Mail) / 28.94 (Ground) / 85.80 (Express) EUR, not taxed in the quote | **2.95 EUR flat per order** | ? [unverified] |
| Estimated total, 8 x 700 pp | 8 x 22.51 = 180.08, + 28.94 Ground = 209.02, + about 7 % VAT ≈ **224 EUR** (about 166 EUR with a 30 % print discount) | 8 x 32.17 + 2.95 = **260.31 EUR** (Sachbuch) / 8 x 39.17 + 2.95 = **316.31 EUR** (Taschenbuch) | 8 x 30.76 = **246.08 EUR** + shipping |
| Private order, no ISBN | yes, as a private-access project [verified] | yes, "Privatdruck" [verified] | yes, product "Print" [verified] |
| Printed in | the facility nearest the destination (FR/UK/US/…), routing is automatic | Germany | Germany |

### Recommendation

1. **Lulu casewrap, US Trade 6x9 in (or A5), 60# cream, matte.** It is still the cheapest true hardcover. The cover format is fully documented and machine-readable: an unauthenticated template API returns exact PDF dimensions for any page count. Cover upload is PDF, which suits a LaTeX/TikZ cover pipeline. Drawbacks:
   - The spine width is quantised in 1/16 in steps, so it does not grow linearly with page count. For the panorama this is harmless as long as the spine art for each volume uses that volume's exact table width.
   - Shipping and import routing are less predictable.
   - The cheap 30 % codes (Black Friday and similar) only appear sometimes.
2. **epubli** is the best German alternative. Shipping is a flat 2.95 EUR, it prints in Germany, the spine formula is clean and continuous, and the customer already knows the service. It costs about 40–90 EUR more for the set. Drawbacks:
   - The cover must be uploaded as a **JPG**, not a PDF.
   - A **production barcode is always printed on the back cover** (about 36 x 13 mm, about 5 mm from the edge) and on the last interior page.
   - The 12.5x19 cm Taschenbuch format is oddly the *most expensive* hardcover at this page count. 13.5x20.5 cm (Sachbuch) is about 7 EUR per copy cheaper.
3. **BoD** costs about the same as epubli's mid formats. Its cover geometry was not verified, so it is only worth pursuing if both of the above fail.

**Panorama design note (applies to every provider):** trimming and cover registration tolerance is about ±3 mm. Lulu states "can shift up to 0.125 in in any direction" for casewrap. Design the spine panorama so that each volume's spine tile still looks right if it is offset by a few millimetres against its neighbours, for example with no thin lines that have to meet exactly across books. Extend the spine art into the hinge and board area on both sides, which is the "printed spine must reach to the edges" requirement.

---

## 2. Lulu (lulu.com)

### 2.1 Products, trims, paper, page limits [verified]

Source: Lulu's public product catalogue as returned by the pricing calculator (`podPackages` GraphQL query on `https://api.lulu.com/graphql/`, used by https://www.lulu.com/de/pricing), and the Book Creation Guide, https://assets.lulu.com/media/guides/en/lulu-book-creation-guide.pdf.

- Binding codes:
  - **CW** = Hardcover **Casewrap**: printed, laminated cover on the board, no jacket.
  - **LW** = **Linen wrap with dust jacket**: cloth-covered board with foil-stamped spine text, plus a printed dust jacket.
  - PB = paperback, CO = coil, SS = saddle stitch.
- A separate "dust jacket on a printed board" product is not offered. Linen with a dust jacket is the jacket option. The linen spine allows only foil text: at most 42 characters, uppercase only (https://help.lulu.com/en/support/solutions/articles/64000282777-upload-your-cover-file). A panorama could only go on the jacket.
- Casewrap is available in all of these trims, each **24–800 pages**:
  - Pocket Book 4.25x6.875 in
  - Novella 5x8 in
  - Digest 5.5x8.5 in
  - **A5 5.83x8.27 in (148x210 mm)**
  - **US Trade 6x9 in (152x229 mm)**
  - Royal 6.14x9.21 in
  - Executive 7x10 in
  - Crown Quarto 7.44x9.68 in
  - Small Square 7.5x7.5 in
  - Square 8.5x8.5 in
  - A4
  - US Letter
  - Small Landscape 9x7 in
  - US Letter Landscape
  - A4 Landscape
- Linen wrap (LW) is only available in Digest, A5, US Trade, Royal, A4 and US Letter, each 24–800 pages.
- Paperback is 32–800 pages; landscape trims max out at 250.
- Paper:
  - 60# uncoated cream
  - 60# uncoated white
  - 80# coated white
- Ink: Standard or Premium, each in B&W or colour.
- Cover finish: glossy or matte.
- Package id scheme, for example `0600X0900.BW.STD.CW.060UC444.MXX` = 6x9, B&W, Standard, Casewrap, 60# Uncoated Cream, 444 PPI, Matte.

### 2.2 Casewrap cover geometry [verified]

Source: Lulu's cover-template service, which the pricing calculator uses and which needs no authentication:

```
https://api.lulu.com/cover/api/v1/template/?binding_type=CW&mode=full&interior_width=6&interior_height=9&num_pages=700&pages_per_inch=444&target=print&theme=lulu2
```

It returns a one-page PDF whose MediaBox is the exact total document size, with labelled guides. I fetched 6x9 at 600, 700 and 800 pages, A5 at 700 pages, and 6x9 at 23 boundary page counts between 500 and 800.

Values printed on the template:
- "WRAP AREA (from wrap edge) 0.625 in (15.87 mm)"
- "SAFETY MARGIN (from wrap edge) 0.625 in" (that is, content must sit inside the board area)
- Barcode area (optional): 3.622 x 1.26 in
- "BOOK TRIM SIZE" is the **board (cover panel) size** = interior trim + 0.25 in in width and + 0.5 in in height

Formula (inches), which matches every template fetched:

```
board_w   = trim_w + 0.25
board_h   = trim_h + 0.50
wrap      = 0.625                      # per side, turned in around the board
total_w   = 2*wrap + 2*board_w + spine = 2*trim_w + spine + 1.75
total_h   = 2*wrap + board_h           = trim_h + 1.75
```

Concrete values:

| Trim | Pages | Spine | Total document (W x H) | Status |
|---|---|---|---|---|
| 6x9 in | 600 | 1.625 in (41.275 mm) | 15.375 x 10.75 in (390.525 x 273.05 mm) | verified |
| 6x9 in | 700 | 1.875 in (47.625 mm) | 15.625 x 10.75 in (396.875 x 273.05 mm) | verified |
| 6x9 in | 800 | 2.125 in (53.975 mm) | 15.875 x 10.75 in (403.225 x 273.05 mm) | verified |
| A5 (5.83x8.27 in) | 700 | 1.875 in | 15.285 x 10.02 in (388.24 x 254.51 mm); board 6.08x8.77 in | verified |
| A5 | 600 | 1.625 in | 15.035 x 10.02 in (381.89 x 254.51 mm) | derived |
| A5 | 800 | 2.125 in | 15.535 x 10.02 in (394.59 x 254.51 mm) | derived |

Other casewrap facts, from https://help.lulu.com/en/support/solutions/articles/64000308572-creating-your-hardcover-casewrap-cover [verified]:
- The board overhangs the text block by about 0.125 in; the range is 0.125–0.25 in.
- The **hinge** is a fold "about 0.25 in (6 mm) from the spine on both front and back covers".
- Spine text needs 0.125 in of clearance on each side.
- Cover images "can shift up to 0.125 inches in any direction".

The template itself does not draw the 0.125 in bleed separately. The 0.625 in wrap area is the bleed/turn-in.

### 2.3 Interior PDF requirements [verified]

Source: Book Creation Guide, pp. 8–11 and 23.

- Single-page PDF (not spreads). All fonts embedded. Transparency flattened. No security. No crop or bleed marks.
- Images 300–600 PPI. Use the sRGB IEC61966-2.1 or GRACoL 2006 profiles; grayscale images with gamma 2.2–2.4.
- Bleed is 0.125 in (3.175 mm) per side.
  - If nothing bleeds, the page size can equal the trim size and Lulu adds the bleed itself.
  - With bleed, 6x9 becomes 6.25x9.25 in and A5 becomes 154x216 mm.
- Safety margin: at least 0.5 in (12.7 mm).
- Recommended gutter, added to the inside margin only:

| Page count | Add to inside | Total inside margin |
|---|---|---|
| < 60 | 0 | 0.5 in / 13 mm |
| 61–150 | 0.125 in / 3 mm | 0.625 in / 16 mm |
| 151–400 | 0.5 in / 13 mm | 1 in / 25 mm |
| 400–600 | 0.625 in / 16 mm | 1.125 in / 29 mm |
| **> 600** | **0.75 in / 19 mm** | **1.25 in / 32 mm** |

- Lulu does not require PDF/X. The guide asks for the settings above and ships Adobe `.joboptions` files.

### 2.4 Price per book [verified]

Source: the `manufacturingCost` GraphQL query on `https://api.lulu.com/graphql/`, which is the pricing calculator's own call. Results were cross-checked against the UI showing "22,51 EUR pro Buch". Prices are in EUR and exclude VAT and shipping.

| Package | 600 pp | 700 pp | 800 pp |
|---|---|---|---|
| 6x9 Casewrap, Std B&W, 60# cream (or white), matte | 20.58 | **22.51** | 24.44 |
| A5 Casewrap, same | 20.58 | **22.51** | 24.44 |
| Digest 5.5x8.5 Casewrap, same | 20.58 | 22.51 | 24.44 |
| Royal 6.14x9.21 Casewrap, same | 24.59 | 27.09 | 29.59 |
| 6x9 Linen + dust jacket, same | 24.47 | 26.40 | 28.33 |
| 6x9 or A5 Paperback, same | 14.34 | 16.27 | 18.20 |

- Derived price model for 6x9, A5 and Digest casewrap: **9.00 EUR + 0.0193 EUR x pages**.
- 6x9 casewrap at 700 pages costs 28.18 USD.
- Volume discounts start only at 100+ copies (5 %).
- The reference fan print paid 120 EUR for 8 books after a 30 % code. That is 171 EUR before the code, or about 21.4 EUR per book, which fits about 640 pages on average.

### 2.5 Shipping to Germany, VAT, customs

- Shipping quotes from the calculator's `dispatcherShippingMethods` query, country DE [verified]:
  - 8 x 6x9 casewrap, 700 pp:
    - Mail 12.84 EUR
    - Ground 28.94 EUR (9–12 days)
    - Express 85.80 EUR
  - 1 copy: Mail 6.19, Priority Mail 12.67, Ground 16.79, Express 43.95 EUR.
  - The set of offered methods changed between identical calls. Mail is not always offered, presumably because the order is routed to a different print facility. Expect Ground at about 29 EUR.
- Print facilities [verified]: "Australia, Canada, France, India, the United Kingdom, and the United States". Orders are routed automatically to the closest available facility, and "orders cannot be sent to specific facilities" (https://help.api.lulu.com/en/support/solutions/articles/64000254640-where-are-the-products-produced-and-shipped-from-). A German order would normally be printed in France, inside the EU, so no customs. It may fall back to the UK or US if France cannot produce it. **Whether France produces casewrap hardcovers is unverified.**
- VAT [verified]: Lulu "charges the VAT rate of the buyer's shipping country for orders within the EU" via its OSS/IOSS registration (https://help.lulu.com/en/support/solutions/articles/64000255321-sales-tax-and-vat). German VAT on printed books is 7 %. The reference order's "10 EUR sales tax" matches 7 % of about 150 EUR. The calculator excludes VAT (https://blog.lulu.com/international-book-shipping/).
- Customs and import duty [unverified]: Lulu does not document duties. Printed books generally carry 0 % EU duty, and Lulu collects VAT at checkout through IOSS/OSS.

### 2.6 Private printing without distribution [verified]

- Books "not intended for Retail Distribution do not require a barcode or ISBN" (Book Creation Guide p. 8).
- A project can be published with **Private Access**: "no one can find the book except you … It won't be listed on our bookstore or through retailers" (https://blog.lulu.com/use-the-order-import-tool/).
- Copies of a project can be bought directly, with no minimum quantity.
- Caution [unverified]: like epubli, Lulu requires that the uploader holds the rights to the content. A fan print of a third-party work is the customer's own risk on every platform.

---

## 3. epubli (epubli.com / epubli.de, Neopubli GmbH, Berlin)

### 3.1 Products [verified]

Sources: https://www.epubli.com/buch/ausstattung and https://www.epubli.com/buch/hardcover.

- Bindings:
  - Softcover (PUR adhesive), 36–784 pages
  - **Hardcover (PUR adhesive), 36–980 pages**; the maximum "depends on the combination of format, binding and paper"
  - Saddle stitch, 4–40 pages
  - Wire-o, 4–500 pages
- Hardcover is a printed, laminated case: "Pappenstärke 2,2 mm und einem Bezug aus 130 g Papier", with a glossy or matte lamination ("Folienkaschierung"). No dust jacket and no linen option was found.
- All 12 formats are available as hardcover:
  - Taschenbuch 12.5x19
  - Sachbuch 13.5x20.5
  - DIN A5 14.8x21
  - Wissenschaft 17x24
  - A4, A6, Kinderbuch 15.6x14.8, Quadrat 20.5x20.5, Bildband 30x29.4, plus the landscape variants
- Papers:
  - 80–90 g cream, matte
  - 80–90 g white, matte
  - 140–150 g, 170 g and 250 g white coated
- The calculator accepted 980 hardcover pages for 12.5x19, 13.5x20.5, A5 and 17x24 on cream paper. It accepted 784 for softcover; 800 was rejected.
- Page counts are rounded **up to a multiple of 4** for hardcover (observed: 697–699 → 700, 701–703 → 704). The FAQ says divisible "durch 4, 6, 8 oder 12" depending on the machine, padded with blank pages (https://www.epubli.com/buch/drucken).

### 3.2 Cover upload and geometry [verified]

- A **full cover** (back + spine + front) can be uploaded. Front and back can also be uploaded separately, in which case epubli generates a grey spine.
- **File format: JPG, at least 300 dpi** (https://epubli.zendesk.com/hc/de/articles/28293312535964).
- A **mandatory production barcode** is printed on the back cover (about 5 mm from the edge, about 3.6 x 1.3 cm) and on the last interior page. It cannot be removed (https://epubli.zendesk.com/hc/de/articles/360004291171).
- Cover dimensions come from epubli's cover calculator endpoint (used by https://www.epubli.de/preise, tab "Maße"):

```
https://www.epubli.de/rest/bookfeatures/coversize?size=<id>&binding=3&paper=<id>&numPages=<n>
```

  - size ids: 9 = Taschenbuch, 10 = Sachbuch, 3 = A5, 11 = Wissenschaft
  - binding ids: 3 = Hardcover, 5 = Softcover
  - paper ids: 7 = cream 80–90 g, 1 = white 80–90 g
  - The response gives `width`, `height`, `pageWidth`, `pageHeight`, `bleed` and `spine` in mm.

  Sample response, Taschenbuch hardcover, 700 pp, cream:
  `{"width":334.95,"height":230,"pageWidth":134,"pageHeight":208,"bleed":11,"spine":44.95}`
- For hardcover, `bleed` = **11 mm** is the wrap/turn-in per side. `pageWidth`/`pageHeight` is the board panel = trim + 9 mm in width and + 18 mm in height.

### 3.3 Price per copy [verified]

Source: the calculator endpoint `https://www.epubli.de/publishing/index/calculate?...`, the same call the Preisrechner makes. B&W, cream 80–90 g, 1 copy, EUR **including VAT** (the AGB says "Sämtliche Preise … beinhalten die jeweils gesetzlich geltende Umsatzsteuer", https://www.epubli.com/agb).

| Format | HC 600 | **HC 700** | HC 800 | HC 980 | Softcover 600 | Softcover 700 | Softcover 784 (max) |
|---|---|---|---|---|---|---|---|
| Taschenbuch 12.5x19 | 34.84 | **39.17** | 43.50 | 51.29 | 15.54 | 17.58 | 19.29 |
| Sachbuch 13.5x20.5 | 28.61 | **32.17** | 35.72 | 42.12 | 24.05 | 27.61 | 30.59 |
| DIN A5 14.8x21 | 29.29 | **32.93** | 36.57 | 43.12 | 24.63 | 28.27 | 31.32 |
| Wissenschaft 17x24 | 50.09 | 56.96 | 63.84 | 76.22 | 44.78 | 51.66 | 57.43 |

- 8 Taschenbuch hardcovers at 700 pp = 313.36 EUR.
- Quantity discounts start at 25 copies: 10 %.

### 3.4 Private order and shipping [verified]

- "Ja, du kannst dein Buch drucken lassen, ohne es zu veröffentlichen" via **Privatdruck**: no ISBN, not listed in shops (https://epubli.zendesk.com/hc/de/articles/360004251812).
- Shipping: **2.95 EUR per order within Germany**, regardless of quantity; 9.95 EUR abroad. Delivery takes about 8–10 working days (https://epubli.zendesk.com/hc/de/articles/360004251512, https://www.epubli.com/buch/hardcover).
- Rights: for private prints epubli's AGB apply and the customer is responsible for having the right to reproduce the content (https://epubli.zendesk.com/hc/de/articles/360004293951).

### 3.5 Interior [verified]

- About 3 mm is trimmed on all sides, so the PDF page should be **trim + 6 mm** in each dimension.
- Do not use crop marks. Do not leave the bleed area white.
- Recommended margins are 2–2.5 cm (https://www.epubli.com/buch/hardcover, https://epubli.zendesk.com/hc/de/articles/360004249992).

---

## 4. Other EU options (short)

| Provider | Private hardcover from 1 copy | Pages | ~700 pp HC price | Notes |
|---|---|---|---|---|
| **BoD – Books on Demand** (Norderstedt) | yes: product "Print", 0 EUR setup, from 1 copy [verified] | Paperback/Hardcover 24–900 [verified] | 13.5x21.5, cream 90 g, matte: **30.76 EUR gross** (28.75 net); 600 pp 27.33; 800 pp 34.19 EUR gross [verified, https://www.bod.de/preise calculator] | Hardcover with a straight or round spine; optional dust jacket; "Hardcover mit Fadenbindung" (sewn) is offered. Full-cover PDF upload with its own Coverrechner; **spine formula and wrap not verified**. Shipping cost not checked. Sources: https://www.bod.de/buch-drucken, https://www.bod.de/buch/hardcover |
| **Mixam** (mixam.de, Mixam EU Ltd) | hardcover casebound offered [verified] | ? [unverified] | not checked | Requires **20 mm bleed on hardcover cover and spine files** (https://mixam.de/hardcoverbooks). Quote calculator only; minimum quantity and page limits unverified. |
| tredition | publishing-oriented | – | – | Not evaluated; geared toward ISBN distribution. |
| Bookfactory.de | – | – | – | Domain is parked or for sale (checked 2026-12-15), so the service appears defunct. |
| buchdrucken.de / Pro Business, wir-machen-druck, Cewe | – | – | – | Not verified. buchdrucken.de redirected to an unrelated page. wir-machen-druck has hardcover data sheets but no per-copy POD price was obtained. Cewe is a photobook service and unsuitable for 700-page text blocks. |

---

## 5. Spine width formulas

Use these to generate cover PDFs. Always use the page count **after** the provider's rounding, including any blank pages added at the end.

### 5.1 Lulu – Hardcover (Casewrap and Linen/Dust Jacket) [verified]

Source: Book Creation Guide p. 14 and https://help.api.lulu.com/en/support/solutions/articles/64000254616-how-is-spine-width-calculated-. Values from 500 to 800 pages were re-checked against the template API.

The spine width depends on paper only through `pages_per_inch=444`, which is the same for all 60#/80# papers. **The exact values are multiples of 1/16 in.** The guide prints rounded values such as 1.563 or 1.688. The template API returns MediaBox widths that are exact sixteenths, for example 15.3125 in at 557–582 pages.

| Pages | Spine (in, exact) | Spine (mm, exact = in x 25.4) |
|---|---|---|
| 0–23 | n/a | n/a |
| 24–84 | 0.25 (4/16) | 6.35 |
| 85–140 | 0.5 (8/16) | 12.70 |
| 141–168 | 0.625 (10/16) | 15.875 |
| 169–194 | 0.6875 (11/16) | 17.4625 |
| 195–222 | 0.75 | 19.05 |
| 223–250 | 0.8125 | 20.6375 |
| 251–278 | 0.875 | 22.225 |
| 279–306 | 0.9375 | 23.8125 |
| 307–334 | 1.0 | 25.40 |
| 335–360 | 1.0625 | 26.9875 |
| 361–388 | 1.125 | 28.575 |
| 389–416 | 1.1875 | 30.1625 |
| 417–444 | 1.25 | 31.75 |
| 445–472 | 1.3125 | 33.3375 |
| 473–500 | 1.375 | 34.925 |
| 501–528 | 1.4375 | 36.5125 |
| 529–556 | 1.5 | 38.10 |
| 557–582 | 1.5625 | 39.6875 |
| 583–610 | 1.625 | 41.275 |
| 611–638 | 1.6875 | 42.8625 |
| 639–666 | 1.75 | 44.45 |
| 667–694 | 1.8125 | 46.0375 |
| 695–722 | 1.875 | 47.625 |
| 723–750 | 1.9375 | 49.2125 |
| 751–778 | 2.0 | 50.80 |
| 779–799 | 2.0625 | 52.3875 |
| 800 | 2.125 | 53.975 |

Rows from 24 to 500 are taken from the guide's table. Their exact sixteenth values were inferred and not re-checked against the API: 0.688 → 11/16 and so on.

Casewrap cover document, in inches:
- `W = 2*trim_w + spine + 1.75`
- `H = trim_h + 1.75`

Layout from left to right:
- wrap 0.625
- back board (trim_w + 0.25)
- spine
- front board (trim_w + 0.25)
- wrap 0.625

Vertically: wrap 0.625, board (trim_h + 0.5), wrap 0.625. The hinge groove is about 0.25 in outside each spine edge. Safety margin is 0.625 in from the wrap edge, which means inside the board.

Lulu paperback, for comparison: `spine_in = pages/444 + 0.06`, or `spine_mm = pages/17.48 + 1.524`. The bleed is 0.125 in.

### 5.2 epubli – Hardcover [verified by API sweep]

Checked at 100, 400, 600, 650, 700, 750, 800, 900 and 980 pages, for the Taschenbuch, Sachbuch, A5 and Wissenschaft formats, on cream and white paper. All values matched exactly.

```
spine_mm  = pages * k + 4.0          # k = 0.0585 (80–90 g cream), 0.0575 (80–90 g white)
panel_w   = trim_w + 9               # board panel (mm)
panel_h   = trim_h + 18
wrap      = 11                       # per side ("bleed" in the API = turn-in around the board)
total_w   = 2*wrap + 2*panel_w + spine_mm = 2*trim_w + spine_mm + 40
total_h   = 2*wrap + panel_h               = trim_h + 40
```

`pages` is the rounded count (multiple of 4 for hardcover). Softcover for comparison: `spine = pages * k` with no +4, panel = trim, bleed 3 mm.

| Format (trim) | Pages | Spine (cream) | Total W x H (cream) | Spine (white) |
|---|---|---|---|---|
| Taschenbuch 125x190 | 600 | 39.10 | 329.10 x 230 | 38.50 |
| Taschenbuch 125x190 | 700 | 44.95 | 334.95 x 230 | 44.25 |
| Taschenbuch 125x190 | 800 | 50.80 | 340.80 x 230 | 50.00 |
| Sachbuch 135x205 | 600 / 700 / 800 | 39.10 / 44.95 / 50.80 | 349.10 / 354.95 / 360.80 x 245 | – |
| DIN A5 148x210 | 600 / 700 / 800 | 39.10 / 44.95 / 50.80 | 375.10 / 380.95 / 386.80 x 250 | – |
| Wissenschaft 170x240 | 700 | 44.95 | 424.95 x 280 | 44.25 |

The hinge position is not documented by epubli [unverified].

### 5.3 BoD [unverified]

BoD offers a Coverrechner in myBoD and states that the page count determines the cover dimensions (myBoD starter kit, https://www.bod.ch/bodfiles/DE-Storage/documents/myBoD-starter-kit.pdf). The formula and the wrap value were not obtained.

---

## 6. Sources

- Lulu Book Creation Guide (PDF): https://assets.lulu.com/media/guides/en/lulu-book-creation-guide.pdf
- Lulu pricing calculator: https://www.lulu.com/de/pricing (backed by `https://api.lulu.com/graphql/` operations `podPackages`, `manufacturingCost`, `dispatcherShippingMethods`)
- Lulu cover template service: `https://api.lulu.com/cover/api/v1/template/?binding_type=CW&mode=full&interior_width=6&interior_height=9&num_pages=700&pages_per_inch=444&target=print&theme=lulu2`
- Lulu casewrap help: https://help.lulu.com/en/support/solutions/articles/64000308572-creating-your-hardcover-casewrap-cover
- Lulu spine width: https://help.api.lulu.com/en/support/solutions/articles/64000254616-how-is-spine-width-calculated-
- Lulu cover upload / linen: https://help.lulu.com/en/support/solutions/articles/64000282777-upload-your-cover-file
- Lulu print locations: https://help.api.lulu.com/en/support/solutions/articles/64000254640-where-are-the-products-produced-and-shipped-from-
- Lulu VAT: https://help.lulu.com/en/support/solutions/articles/64000255321-sales-tax-and-vat
- Lulu shipping/VAT blog: https://blog.lulu.com/international-book-shipping/
- Lulu private access: https://blog.lulu.com/use-the-order-import-tool/
- Lulu products: https://www.lulu.com/print-api/products
- epubli Ausstattung: https://www.epubli.com/buch/ausstattung
- epubli Hardcover: https://www.epubli.com/buch/hardcover
- epubli Preise: https://www.epubli.com/buch/preise; calculator https://www.epubli.de/preise (endpoints `https://www.epubli.de/publishing/index/calculate`, `https://www.epubli.de/rest/bookfeatures/coversize`)
- epubli Buch drucken FAQ: https://www.epubli.com/buch/drucken
- epubli AGB: https://www.epubli.com/agb
- epubli help, cover: https://epubli.zendesk.com/hc/de/articles/28293312535964
- epubli help, Privatdruck: https://epubli.zendesk.com/hc/de/articles/360004251812
- epubli help, barcode: https://epubli.zendesk.com/hc/de/articles/360004291171
- epubli help, Beschnitt: https://epubli.zendesk.com/hc/de/articles/360004249992
- epubli help, Versand: https://epubli.zendesk.com/hc/de/articles/360004251512
- epubli help, fremde Inhalte: https://epubli.zendesk.com/hc/de/articles/360004293951
- BoD: https://www.bod.de/buch-drucken, https://www.bod.de/preise, https://www.bod.de/buch/hardcover
- Mixam hardcover: https://mixam.de/hardcoverbooks
