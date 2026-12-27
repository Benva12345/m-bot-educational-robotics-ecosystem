# M-Bot business plan (first generation)

> **Updated 2026-12-27 (rev B, rover body):** the product uses **4×AA cells (NiMH or alkaline) with no on-board charger** and no lithium battery. The main body is the Mars rover; the tractor body fits the same chassis. All costs, margins and break-even figures below come from `business/COSTS.md` (rev B, rover). Li-ion items (UN 38.3, charger safety, NTC) no longer apply. AA-cell items do: an alkaline-charging warning, a battery cover that needs a tool, and polarity marking.

Source of numbers: `business/prices.csv` (verified vs ESTIMATE) and `business/COSTS.md` (generated). Currency EUR. VAT parameter: 21% (Lithuania/EU standard rate; change in `cost_model.py`). Retail prices below include VAT unless stated. Nothing here is legal or tax advice.

## 1. Headline findings
All figures are EUR per robot, rover body, AA cells not included, VAT not reclaimed, unless stated.

| Item | Result |
|---|---|
| Batch of 5, PCBs ordered 30 at a time | **EUR 29.75** - target EUR 40 **met** |
| Batch of 5, 5-board PCB order | EUR 40.56 - just above target |
| Batch of 5 with 4 alkaline cells included | EUR 31.64 |
| Batch of 5 with VAT reclaimed | EUR 25.27 |
| Batch 50 / batch 500 | EUR 26.83 / EUR 23.23 |
| Tractor body instead of rover | EUR 28.88 (batch 5) |
| Why the order size matters | JLC fixed fees, shipping and customs are shared by all boards in an order: the PCB line is EUR 3.22 per robot with 30 boards and EUR 13.51 with 5 |
| Biggest single lines (batch 5) | filament and machine time 8.25, microcontroller 3.65, PCB share 3.22, other board parts 2.98, motors 2.40, sensors 2.30 |
| Claw add-on (optional, separate) | EUR 6.13 per module incl. labour, retail EUR 16.90 |

Recommendation: order PCBs about 30 at a time from the first batch (one JLC order covers six batches of 5). That keeps every robot under EUR 40 from the start. Kit-part prices (motors, sensors, cables) are AliExpress-class ESTIMATES, about ±EUR 3 per robot, until real parts are bought. Cost-down actions are in `COSTS.md` and section 7.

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
| Battery transport test summary | UN 38.3 | 0 | not needed in rev B (AA cells, no lithium) |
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
Costs (rover, cells excluded): batch 5 EUR 29.75, batch 50 EUR 26.83, batch 500 EUR 23.23. Per-sale extra: payment fee ~3%, shipping+packaging EUR 6-10 (ESTIMATE), returns/warranty reserve 3%, support reserve. Gross margin = 1 - unit cost / net price, before those extras and before any reseller.

| Offer | Retail incl. 21% VAT | Net of VAT | Unit cost (batch 50) | Gross margin |
|---|---:|---:|---:|---:|
| **M-Bot Kit (B2C, pre-assembled electronics + printed parts, child assembles)** | **EUR 119** | 98.35 | 26.83 | ~73% |
| School class pack, 10 kits (each EUR 99 incl. VAT = EUR 990; ex-VAT EUR 818) | EUR 990 | 818 | 268 | ~67% (incl. teacher guide + 1 spare-parts kit, + EUR 60 shipping) |
| STEM club pack, 5 kits | EUR 545 (EUR 109 each) | 450 | 134 | ~70% |
| Spare-parts kit (wheels, tyres, ball, screws, cables) | EUR 12 | 9.92 | ~3 | ~70% |
| Claw add-on module (MG90S servo, printed arm, adapter cable; see `COSTS.md` ARM_MODULE) | EUR 16.90 | 13.97 | 6.13 (batch 5, incl. labour) | ~56% |
| AA NiMH cell set (4 cells, optional) | EUR 9 | 7.44 | ~5 (ESTIMATE) | ~33% |

A reseller (shop) margin of 30-35% would cut the kit margin to about 58-61%, so a shop channel is affordable; sell direct first while volumes are small. Batch-5 pilot units: sell at cost to pilot schools, or take pre-orders at EUR 99 to validate demand.

**Subscription:** recommend **no mandatory subscription**. All levels free; optional later "Classroom" add-on (teacher dashboard, class reports) EUR 4-6/class/month once running costs justify. Reasons: parents and teachers distrust paywalls on children's apps; platform cost is ~EUR 40/month fixed so margin comes from hardware; avoids payment/consumer-law (EU) complexity for in-app purchases (store 15-30% commissions on subscriptions bought in-app).

## 6. Break-even
Contribution per kit (B2C, batch 50) = 98.35 net - 26.83 cost - 3% fees (~3) - shipping/packaging (~8) - returns reserve (~3) ≈ **EUR 57**. Break-even units = one-time costs / contribution, plus annual fixed costs (~EUR 1,500-3,000 incl. hosting, insurance, registrations).

| Scenario | One-time | Units to recover (EUR 57) |
|---|---:|---:|
| Lean | 10,000 | ~175, plus ~25-55 a year for fixed costs |
| Full | 34,000 | ~600 |

Pilot units: EUR 29.75 each when 30 boards are ordered at once (the other 25 boards are stock for later batches), or EUR 40.56 with a 5-board order. At the EUR 99 pilot price (net EUR 81.82) both leave a positive margin before shipping. The real risk at pilot stage is the up-front cost of the first order, not the unit margin.

## 7. Cost-down roadmap
Already done in rev B: 4×AA box instead of 18650 + charger, basic LEDs instead of RGB, JLC extended part types cut from 11 to 4, PCBs ordered 30 at a time. Remaining levers:
1. Register as VAT payer to reclaim input VAT (batch 5: EUR 29.75 -> 25.27).
2. Buy real motors, ultrasonic modules and cables and replace the ESTIMATE prices with actual totals (shipping and IOSS VAT included).
3. Make the line sensors an add-on pack (saves the sensor share for buyers who don't need them).
4. Reduce print time and filament: the rover takes 255 g and 26 h; filament and machine time is the largest single line (EUR 8.25).
5. Order PCBs in larger lots once demand is proven (batch 50: EUR 26.83; batch 500: EUR 23.23).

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
| Real part prices differ from estimates | margin | prices are ±EUR 3 per robot; buy one parts set and re-run `cost_model.py` before pricing |
| Compliance cost/time (RED cybersecurity, toy rules) | cannot sell | budget 8-25k; early pre-scan; keep BLE-only with minimal attack surface |
| AA cells in a children's toy (leaks, attempts to recharge alkaline cells) | safety | screw-secured battery cover, polarity marking, "do not recharge alkaline cells" warning, recommend NiMH |
| Toy Safety Regulation 2025/2509 (applies 1 Aug 2030) | redesign (DPP, chemicals) | design to the stricter text now; check at each production run |
| Battery Regulation removability (from 18 Feb 2027) | design | cell in holder behind a screw cover satisfies "commercially available tool" per Commission guidance |
| GDPR children's data | fines/reputation | adult-owned accounts, no child email/DOB, DPIA, EU hosting |
| Component supply (ESP32-C3-MINI stock ~650 at LCSC snapshot; DRV8833 PWPR obsolete tube variant) | delay | use JLC-stocked part numbers, second-source LDO/MOSFETs |
| iOS BLE requires native wrapper and App Store review | delay | Capacitor build; TestFlight for pilots |
| Single founder time | schedule | keep scope to MVP |
