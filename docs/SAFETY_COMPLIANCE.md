# M-Bot - EU safety and compliance map (research, 2026-12-21)

> **Rev B note (2026-12-23):** the product now uses **4×AA cells (NiMH or alkaline) with no on-board charger**, not the 18650 + BQ24075 described in places below. Current costs are in `business/COSTS.md` (rev B). Li-ion-specific items (UN 38.3, charger safety, NTC) no longer apply. AA-cell items do: an alkaline-charging warning, a battery cover that needs a tool, and polarity marking.

**This document does not claim compliance.** M-Bot is "designed with these requirements in mind"; every item needs testing and a signed Declaration of Conformity (DoC) by the manufacturer. Not legal advice; confirm with a notified lab/lawyer. Items marked (BK) come from background knowledge and were not verified by search in this session.

## 1. Applicable legislation
| Instrument | Status / date | What it means for M-Bot | Source |
|---|---|---|---|
| Toy Safety Directive 2009/48/EC | **Still the law until 1 Aug 2030** | M-Bot (marketed for children 8-14, i.e. under 14) is a toy: CE marking, EN 71 series, EN 62115 | Baker McKenzie; Commission page |
| Toy Safety Regulation (EU) 2025/2509 | Published OJ 12 Dec 2025; in force 1 Jan 2026; **applies 1 Aug 2030** (4.5-year transition); repeals 2009/48/EC then. Adds Digital Product Passport for toys. Early provisions on member-state/conformity-body duties apply from entry into force | Design now to the stricter text (DPP data, chemicals); recheck before each batch. One source (Nemko) mentions Aug 2028 - unverified, check EUR-Lex text | single-market-economy.ec.europa.eu; Baker McKenzie; Intertek; EUR-Lex ELI reg/2025/2509 |
| EN 71-1 / -2 / -3 | harmonised under 2009/48/EC | mechanical/physical; flammability; migration of 19 elements | |
| EN IEC 62115:2020/A11:2020 electric toys | harmonised under 2009/48/EC | **battery compartment screws must be captive** (new clause 13.4-6), screwdriver needed to open, swallowed-battery warnings, temperature limits, charging | stc.group; iteh.ai |
| RED 2014/53/EU | applies (radio: BLE/Wi-Fi) | essential requirements Art. 3.1a (safety, EN 62368-1/EN 62479), 3.1b (EMC, EN 301 489-1/-17), 3.2 (radio, EN 300 328 v2.x). ESP32-C3-MINI-1 is a pre-certified **module** (Espressif test reports) - reduces radio testing but end product still needs EMC/safety and a documented integration (antenna keep-out, power) | |
| RED Delegated Regulation (EU) 2022/30 (cybersecurity: Art. 3.3 d/e/f) | **applies from 1 Aug 2025** (postponed from 1 Aug 2024) | Applies to internet-connected radio equipment and to **toys / childcare equipment** (3.3 e data protection, f fraud). Harmonised standards EN 18031-1/-2/-3:2024 cited in OJ by Implementing Decision (EU) 2025/138 (Jan 2025) **with restrictions**: access-control clauses for toys/childcare in EN 18031-2 (6.1.3-6.1.6) and no-password options (6.2.5.1/6.2.5.2) - so presumption of conformity is incomplete, notified-body route or documented additional analysis is probable. BLE-only direct-connection with no cloud endpoint on the robot reduces exposure | EUR-Lex 2025/138; SGS; TUV SUD; UK gov factsheet |
| GPSR (EU) 2023/988 | applies since 13 Dec 2024 (BK) | general safety, risk analysis, traceability (batch/serial), manufacturer + EU contact on product, warnings, product-safety info in local language, incident reporting (Safety Business Gateway) | |
| Battery Regulation (EU) 2023/1542 | Art. 11 removability/replaceability from **18 Feb 2027**; Art. 13 labelling from ~**18 Aug 2026** (may shift with implementing acts); Art. 11(2) derogations; a draft delegated act of 14 Jul 2026 amends 11(2) - status not found | Cell in holder behind a screw cover = removable with commercially available tools (Commission guidance on entire batteries not cells); label: capacity, chemistry, crossed-bin, separate-collection symbol; instructions; check toy-specific treatment | environment.ec.europa.eu; Baker McKenzie; CMS |
| WEEE 2012/19/EU | applies | producer registration per country sold, crossed-bin marking, take-back/compliance scheme | (BK) |
| RoHS 2011/65/EU | applies | declaration of conformity from supplier data; JLC offers lead-free HASL | (BK) |
| Packaging and Packaging Waste Reg. (EU) 2025/40 | applies from Aug 2026 (BK) | packaging marking/EPR registration | (BK) |
| REACH / toy chemical rules | applies | PLA/TPU colourants; ask filament maker for EN 71-3 reports | |
| GDPR (EU) 2016/679 Art. 8 | applies | see section 4 | |
| UN 38.3 | transport | cell supplier's test summary; carry it on file; ship with carrier compliant for Li-ion (UN3481 packed with / contained in equipment) | (BK) |

## 2. Product-level design obligations (checklist)
| Topic | Requirement | M-Bot design measure | Verification needed |
|---|---|---|---|
| Choking hazard | Toys for <3 y: no small parts. M-Bot is **not** for <3 | Label "Not suitable for children under 3 years - contains small parts"; use small-parts cylinder on removable parts | EN 71-1 |
| Age labelling | 8+ (assembly: adult help for batteries/charging) | Box, manual, app | |
| Warnings | EN 71-1 / 62115: battery warnings, "charge only with ... adult supervision", do not short-circuit, keep away from water | print in manual and on bottom of robot | |
| Battery compartment | screw-closed, captive screws, polarity marked | printed cover with captive screw (mech team), reverse-polarity FET on PCB | EN 62115 |
| Safe charging | USB-C 5 V charger IC with NTC, input OVP, safety timer, charge <= 0.5C; motors disabled while charging; **only use a separate power supply meeting EN 62368-1 / EN 62115 clause on supply (SELV)** | in electronics design | thermal test charge + abnormal tests |
| Temperature | accessible surface temperature limits during charge/drive | thermocouples on cell, charger, motor driver, battery compartment surface | EN 62115 |
| Short-circuit/over-discharge | protected 18650 (PCM) + firmware cut-off 3.30 V | spec | |
| Moving parts / pinch | gears enclosed, wheel gap, sharp edges R>0.5 mm | mechanical | EN 71-1 |
| Noise | piezo limited level | firmware cap | EN 71-1 acoustic (BK) |
| Ultrasonic | 40 kHz emission low level, no hearing hazard at toy levels (verify) | | measure |
| Chemical | PLA/TPU without heavy-metal pigments | supplier EN 71-3 reports | EN 71-3 |
| Instructions & traceability | type/batch/serial, manufacturer name+address+email, EU address | serial = BLE MAC on label | GPSR |
| CE marking, DoC, technical file | kept 10 years; DoC lists directives/standards | technical file template in MANUFACTURING.md | |
| Data/privacy by design | no mic/camera, BLE only | | |

## 3. Testing plan and budget (ESTIMATES; get lab quotes)
| Test | Standard | EUR est. | Source quality |
|---|---|---:|---|
| EN 71-1 | | 600-1,800 | jjrlab.com USD 350-780 simple |
| EN 71-2 | | 250-600 | jjrlab.com USD 200-500 |
| EN 71-3 | | 600-1,500 | ESTIMATE per material |
| EN IEC 62115 | | 2,000-5,000 | ESTIMATE |
| RED EMC + safety + RF exposure | EN 301 489-1/-17, EN 62368-1, EN 62479, (EN 300 328 module report reuse) | 3,000-9,000 | ESTIMATE |
| RED cybersecurity | EN 18031-1/-2/-3 | 2,000-6,000 | ESTIMATE |
| Battery docs / UN 38.3 | | 0-500 | from cell supplier |
| **Total** | | **8,000-25,000** | |

## 4. GDPR and children
| Item | Position |
|---|---|
| Art. 8 | Consent for information-society services offered directly to a child: default age **16**, member states may lower to **13**. Examples: Germany 16, Austria 14 (CIPL 2018, dated); Lithuania 14, France 15 (BK, unverified), Spain/Italy 14, Belgium/Denmark/Finland/Sweden 13, Poland/Netherlands/Ireland 16 (BK). Users are 8-14, so **the account holder is always an adult** who gives consent; controller must make reasonable efforts to verify parental authority (email verification + checkbox with consent version/timestamp, per SPEC) |
| Data minimisation | no child email, birth date, real name, location, photos; child login by family code + username + PIN; store progress, XP, achievement ids only; robot stores only trim/name in NVS |
| Roles | M-Bot company = controller; Supabase = processor. Sign Supabase DPA; use EU (Frankfurt) region; check SCCs for sub-processors |
| DPIA | **Recommended** (children = vulnerable data subjects; systematic tracking of children's progress) even if risk is low; keep a short record of processing (Art. 30) |
| Rights | parent can export/delete child profile in-app; retention (e.g. delete after 24 months inactivity); breach procedure 72 h |
| Cookies/analytics | none for children; no third-party ad SDKs; no behavioural profiling |
| Transparency | child-friendly privacy summary + full policy for parents; Art. 12 language |
| App stores | Apple Kids/Google Families policies if "for kids" category; no analytics SDKs without review; Google "Designed for Families" restrictions on permissions (BLE location permission rationale) |
| Digital Services / DSA | no user-generated content, no chat -> minimal DSA exposure |

## 5. Open questions for lab / lawyer
1. Is M-Bot a toy under 2009/48/EC (age 8-14, educational kit)? Assumed yes.
2. Which EN 18031 parts apply; is notified-body assessment required given the toy restriction?
3. Can the Espressif module reports cover EN 300 328 for the end product with a PCB antenna in a plastic shell?
4. Toy-specific interplay of Battery Regulation Art. 11 with an enclosed screw compartment.
5. Product Safety Gateway registration and EU Responsible Person if the manufacturer is outside the EU (not applicable if EU-based).
