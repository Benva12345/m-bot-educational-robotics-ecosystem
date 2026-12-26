# M-Bot business plan (first generation)

> **Rev B note (2026-12-23):** the product now uses **4×AA cells (NiMH or alkaline) with no on-board charger**, not the 18650 + BQ24075 described in places below. Current costs are in `business/COSTS.md` (rev B). Li-ion-specific items (UN 38.3, charger safety, NTC) no longer apply. AA-cell items do: an alkaline-charging warning, a battery cover that needs a tool, and polarity marking.

Source of numbers: `business/prices.csv` (verified vs ESTIMATE) and `business/COSTS.md` (generated). Currency EUR. VAT parameter: 21% (Lithuania/EU standard rate; change in `cost_model.py`). Retail prices below include VAT unless stated. Nothing here is legal or tax advice.

## 1. Headline findings
| Item | Result |
|---|---|
| Per-robot hardware cost, batch of 5 (gross, VAT not reclaimed) | **EUR 68.20** - target EUR 40 **not met** |
| Same, optimised (VAT reclaimed, cheaper motor/ultrasonic, no line sensors, fewer JLC extended parts) | EUR 48.61 - still above target |
| Batch 50 / batch 500 (base) | EUR 46.62 / EUR 39.69 (500 is the first batch meeting EUR 40 on gross costs) |
| Why batch 5 is expensive | JLC fixed fees (~$51 per order incl. 11 extended-part feeder fees), shipping/customs/VAT on a tiny parcel = EUR ~19.65 per robot for "PCB" alone |
| Biggest single lines | PCB/PCBA overhead 19.65, battery+holder 11.74, filament+machine time 7.91, sensors 5.68, connectors/cables 5.62 |

Recommendation: treat the EUR 40 target as a **batch-50+ target**. For the first 5 units accept ~EUR 50-70 each (they are pilot units) and price the product on batch-50 costs. Cost-down actions are listed in `COSTS.md` (levers) and section 7 here.

## 2. One-time development costs
| Item | Low | High | Basis |
|---|---:|---:|---|
| Prototype PCB rounds (2-3 spins, 5 pcs each, express) | 150 | 400 | ESTIMATE from JLC fee table in prices.csv |
| 3D printer (if none owned; Prusa MK4/Bambu-class) | 0 | 800 | ESTIMATE, not researched |
| Test equipment (bench supply, multimeter, thermocouple logger, USB power meter, calipers) | 150 | 500 | ESTIMATE |
| App-store accounts: Google Play $25 once; Apple Developer $99/yr | ~140 | ~140 | figures from background knowledge, NOT verified this session |
| Compliance testing (see 3) | 8,000 | 25,000 | ESTIMATE (weak sources) |
| Legal: privacy policy/ToS, DPIA review, DoC drafting | 1,000 | 3,000 | ESTIMATE |
| Product liability insurance (annual) | 400 | 1,500 | ESTIMATE |
| WEEE / battery producer registration (per country, recurring) | 200 | 1,000 | ESTIMATE; varies by member state |
| Educational content, branding, manual (own labour) | 0 | 2,000 | ESTIMATE |
| **Total one-time (first year)** | **~10,000** | **~34,000** | |

## 3. Certification / testing budget (ranges are ESTIMATES; get written lab quotes)
| Test | Standard | Est. EUR | Notes / source |
|---|---|---:|---|
| Mechanical/physical (small parts, sharp edges, torque/tension, drop) | EN 71-1 | 600-1,800 | vendor pages: EN 71-1 USD 350-780 for simple toys (jjrlab.com); complex electric toy higher |
| Flammability | EN 71-2 | 250-600 | USD 200-500 on same source |
| Chemical (heavy metals in accessible materials: PLA, TPU, paint) | EN 71-3 | 600-1,500 | per material; sample prices vary widely (compliancegate.com teddy example EUR 400-2,000 for 71-1/2/3 combined) |
| Electric toy safety incl. battery compartment, temp. rise, abnormal tests, charging | EN IEC 62115:2020/A11:2020 | 2,000-5,000 | no public price found |
| Radio: module is pre-certified (Espressif) but the **end product** still needs RED evidence; EN 300 328 may be reused/partial, EN 301 489-1/-17 EMC, EN 62368-1 (or via EN 62115), EN 62479 RF exposure | RED 2014/53/EU | 3,000-9,000 | no public price found; bluetooth-speaker example EUR 1,200-2,000 (compliancegate.com) is low-end |
| Cybersecurity | EN 18031-1/-2/-3 (RED DA 2022/30) | 2,000-6,000 | no price found; assessment may be self-declared with a documented analysis, notified body needed if standard not (fully) applied |
| EMC emissions (charger/USB-C attached) | EN IEC 55032/55035 or via RED EN 301 489 | in line above | |
| Battery transport test summary | UN 38.3 | 0 (cell supplier) | request report from cell maker; cell must be a name-brand with report |
| Battery Regulation / WEEE / RoHS documentation | (EU) 2023/1542, 2012/19/EU, 2011/65/EU | 500-2,000 | mostly supplier declarations + registration |
| **Total testing** | | **~8,000-25,000** | |
Cost-saving: one lab doing the full bundle; test one production-intent unit; reuse Espressif reports; avoid paint; use certified cell and charger IC datasheets.

## 4. Recurring costs
| Item | Cost | Basis |
|---|---:|---|
| Supabase Free | $0 | pauses after 1 week of inactivity - **not acceptable for production** (supabase.com/pricing, docs) |
| Supabase Pro | ~$25/month (~EUR 23) | supabase.com/pricing, first project included; plus usage overage |
| Domain | EUR 10-20/yr | ESTIMATE |
| Transactional email (password reset) | $0-20/month | ESTIMATE; Supabase built-in SMTP is rate-limited; use own SMTP/provider free tier |
| Apple Developer | $99/yr | not verified |
| Product liability insurance | see above | |
| Support time | 0.2-0.5 h per robot sold | own time |
Fixed software run cost ~EUR 30-45/month = EUR 360-540/yr.

## 5. Pricing
Costs: batch 5 EUR 68, batch 50 EUR 47, batch 500 EUR 40 (gross). Per-sale extra: payment fee ~3%, shipping+packaging EUR 6-10 (ESTIMATE), returns/warranty reserve 3%, support reserve.
| Offer | Retail incl. 21% VAT | Net of VAT | Unit cost (batch 50) | Gross margin before channel |
|---|---:|---:|---:|---:|
| **M-Bot Kit (B2C, pre-assembled electronics + printed parts, child assembles)** | **EUR 119** | 98.35 | 46.62 | ~53% |
| School class pack, 10 kits (each EUR 99 incl. VAT = EUR 990; ex-VAT EUR 818) | EUR 990 | 818 | 466 | ~43% (incl. teacher guide + 1 spare-parts kit, + EUR 60 shipping) |
| STEM club pack, 5 kits | EUR 545 (EUR 109 each) | 450 | 233 | ~48% |
| Spare-parts kit (wheels, tyres, ball, screws, cables) | EUR 12 | 9.92 | ~3 | ~70% |
| Arm add-on module (MG90S servo, printed arm, adapter cable; see `COSTS.md` ARM_MODULE) | EUR 16.90 | 13.97 | 6.13 (batch 5, incl. labour) | ~56% |
| Replacement 18650 + fitted | EUR 18 | | ~9 | |
Reseller (shop) margin 30-35% would cut kit margin to ~25% - sell direct first. Batch-5 pilot units: sell at cost to pilot schools / pre-order EUR 99 to validate.

**Subscription:** recommend **no mandatory subscription**. All levels free; optional later "Classroom" add-on (teacher dashboard, class reports) EUR 4-6/class/month once running costs justify. Reasons: parents and teachers distrust paywalls on children's apps; platform cost is ~EUR 40/month fixed so margin comes from hardware; avoids payment/consumer-law (EU) complexity for in-app purchases (store 15-30% commissions on subscriptions bought in-app).

## 6. Break-even
Contribution per kit (B2C, batch 50) = 98.35 net - 46.62 cost - 3% fees (~3) - shipping/packaging (~8) - returns reserve (~3) ~ **EUR 34**. Break-even units = one-time costs / contribution, plus annual fixed (~EUR 1,500-3,000 incl. hosting, insurance, registrations).
| Scenario | One-time | Units to recover (EUR 34) |
|---|---:|---:|
| Lean | 10,000 | ~300 + yearly fixed ~60/yr |
| Full | 34,000 | ~1,000 |
First 5 units at EUR 68 cost have negative margin; treat as R&D.

## 7. Cost-down roadmap
1. Order PCBA in 50s (JLC fixed fees and shipping amortised: PCB line 19.65 -> 3.45).
2. Replace extended JLC parts with basic ones; check LCSC stock (each extended part is $3.07/order).
3. Source motors and ultrasonic modules from a bulk supplier (ESTIMATE saves ~EUR 4/robot).
4. Make line sensors an add-on pack.
5. Register as VAT payer to reclaim input VAT (-17%).
6. Negotiate cells in 50+ lots; an unprotected cell + on-board protection is **not** recommended (safety).

## 8. Target markets / channels
| Segment | Why | Channel |
|---|---|---|
| Schools (primary/lower secondary), class pack | Technology curricula in EU, teacher dashboard, Chromebooks supported through Web Bluetooth | direct to teachers, school fairs, regional STEM networks, EU school-purchase portals |
| STEM clubs / maker spaces / libraries | Repeat purchases, workshops | direct, Meetup/maker communities |
| Parents (children 8-14) | Gift market | own webshop (Shopify/WooCommerce), marketplace listing after compliance, crowdfunding (needs CE evidence) |
Go-to-market order: 3-5 pilot classes -> iterate -> compliance testing -> webshop.

## 9. Risks
| Risk | Impact | Mitigation |
|---|---|---|
| Hardware cost > target at small batch | margin | price on batch-50 cost; cost-down list |
| Compliance cost/time (RED cybersecurity, toy rules) | cannot sell | budget 8-25k; early pre-scan; keep BLE-only with minimal attack surface |
| Li-ion cell in a children's toy | safety/recall | protected branded cell with UN 38.3 report, screw-secured compartment, temp limits, test charging |
| Toy Safety Regulation 2025/2509 (applies 1 Aug 2030) | redesign (DPP, chemicals) | design to the stricter text now; check at each production run |
| Battery Regulation removability (from 18 Feb 2027) | design | cell in holder behind a screw cover satisfies "commercially available tool" per Commission guidance |
| GDPR children's data | fines/reputation | adult-owned accounts, no child email/DOB, DPIA, EU hosting |
| Component supply (ESP32-C3-MINI stock ~650 at LCSC snapshot; DRV8833 PWPR obsolete tube variant) | delay | use JLC-stocked part numbers, second-source LDO/MOSFETs |
| iOS BLE requires native wrapper and App Store review | delay | Capacitor build; TestFlight for pilots |
| Single founder time | schedule | keep scope to MVP |
