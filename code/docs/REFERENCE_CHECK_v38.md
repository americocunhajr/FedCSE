# Reference check of the DCE manuscript (v38, 8 December 2026)

All 70 entries of `manuscript/references.bib` were checked: 44 entries with a DOI against the publisher, registry or indexing record, and 26 standards, specifications, datasets, software and web pages against their official pages. For each entry the check covered existence, author names as printed and their order, title, venue, volume, issue, pages or article number, year, DOI, version and URL.

## Result

All 70 references exist and point to the intended work. Six entries carried substantive errors and are corrected. Seven entries were completed or brought closer to the published form. The remaining 57 match their sources. Two details could not be settled from public pages and are left to the author (end of this section).

### Corrections

| Key | Error in v37 | Correction | Evidence |
|---|---|---|---|
| Leo2024 | Ten authors listed without "et al."; the article has 18 | Full list of 18 authors in printed order | PMC record of PLOS ONE 19(9):e0309210 (18 authors, Leo … Soiland-Reyes); arXiv 2312.07852 v2 |
| HaywoodAlexander2024 | Article number e30 | e31 | CUP article page ("Data-Centric Engineering, Volume 5, 2024, e31"); current CUP PDF ("Cite this article: … 5, e31"); DCE special collection page; Crossref record archived in October 2026 (`article-number: e31`). The e30 in v30–v37 came from the reference line of the corrigendum (DCE 6, e8, doi 10.1017/dce.2024.61), which corrects the funding statement only, and from an older PDF copy. The v30 note in `code/SOURCE_VERIFICATION_v30.md` that "e30 corrects e31" is wrong |
| Horsch2020Semantic | Last author given as "Leite Cavalcanti, W." | "Cavalcanti, W. L." | Crossref (given "Welchy Leite", family "Cavalcanti"); arXiv 1908.02335 ("W. L. Cavalcanti") |
| CunhaSIAM2026 | Title "…Needs Federated Artificial Intelligence Infrastructure"; issue 59(8), October 2026, with the October issue URL | Title "Computational Science and Engineering Needs Federated AI Infrastructure"; volume 59; note "Letter to the Editor, published online 2 November 2026"; issue number and October-issue URL removed | SIAM News Letters to the Editor listing and a SIAM activity-group page, both dated 2 November 2026. The September 2026 issue is 59(7), so a letter posted on 2 November is unlikely to belong to the October issue 59(8). The article page itself could not be opened (SIAM blocks automated retrieval) |
| Semenova2025SMRS | Cited as arXiv preprint 2502.06753 v3 | Advances in Neural Information Processing Systems 38 (NeurIPS 2025), Position Paper Track, doi 10.52202/085713-1451 | NeurIPS 2025 proceedings page; arXiv v3 comment "Accepted at … NeurIPS 2025" |
| JHTDBChannelREADME2026 | URL `turbulence.pha.jhu.edu/docs/README-CHANNEL.pdf` (old host); descriptive title | URL `https://turbulence.idies.jhu.edu/docs/channel/README-CHANNEL.pdf`; title "Turbulent channel flow data set (README-CHANNEL)", the heading of the document; accessed 8 December 2026 | Current JHTDB site and README |

### Completions

| Key | Change | Evidence |
|---|---|---|
| Pinto2022 | "time–space-evolving" with an en dash, as printed | CUP PDF of DCE 3:e19 |
| Ohana2024Well | Pages 44989–45037 and proceedings DOI 10.52202/079017-1430 added; arXiv URL dropped | NeurIPS 2024 proceedings page |
| Akhtar2024 | Proceedings DOI 10.52202/079017-2610 and track note added | NeurIPS 2024 proceedings page (31 authors confirmed in printed order) |
| Takamoto2022 | Proceedings DOI 10.52202/068431-0117 added; arXiv URL dropped | proceedings.com record of NeurIPS 35, pp. 1596–1611 |
| Mitchell2019 | Booktitle written out: "Proceedings of the Conference on Fairness, Accountability, and Transparency (FAT* '19)", publisher ACM | ACM reference block on the paper; DOI 10.1145/3287560.3287596 |
| W3C2013 | Author "W3C" replaced by the editors named on the Recommendation, L. Moreau and P. Missier. In the text the citation now reads "Moreau and Missier, 2013" | W3C REC-prov-dm-20130430 |
| SosnovikTOP | Title "TOP: Topology Optimization Process", the repository heading | GitHub ISosnovik/top |

### For the author

1. **SIAM News letter.** Confirm the print issue (most likely volume 59, issue 9, November 2026) and the direct article URL, then add `number` and `url` to `CunhaSIAM2026`. Until then the entry carries only what SIAM's own pages show.
2. **SMRS author order.** The arXiv v3 PDF, which carries the NeurIPS 2025 footer, lists Semenova, Sheinkman, Hitge, Hall, Cockayne; the NeurIPS proceedings landing page lists Semenova, Hall, Hitge, Sheinkman, Cockayne. The bibliography keeps the order printed on the paper. The proceedings PDF could not be opened to decide; check it if a reviewer raises the point.
3. **Mitchell2019 pages.** Pages 220–229 are confirmed by citing literature and match the ten-page ACM format, but the ACM landing page itself could not be opened.

## Per-entry record

Status: **C** corrected, **A** completed, **V** verified unchanged, **V\*** verified unchanged earlier (date given) and not re-fetched today.

| # | Key | Status | Checked against |
|---|---|---|---|
| 1 | Barker2022 | V | DOAJ, PMC: 11 authors in order; Sci Data 9:622 (2022) |
| 2 | DataCite2026 | V | DataCite schema site: version 4.7 released 3 Mar 2026; suggested citation matches; doi 10.14454/qdd3-ps68 |
| 3 | DeSmedt2020 | V | MDPI/CORE PDF: Publications 8(2), 21 (2020) |
| 4 | Draxl2019 | V | IOP PDF: J. Phys.: Mater. 2 (2019) 036001 |
| 5 | Gebru2021 | V | Crossref via CiNii, Microsoft Research: CACM 64(12):86–92; 7 authors |
| 6 | Jain2013 | V | DOAJ, LBL: APL Mater. 1(1):011002; 11 authors in order |
| 7 | Karls2020 | V | JCP PDF: 153, 064104 (2020); 6 authors |
| 8 | Leo2024 | C | PMC, arXiv (see Corrections) |
| 9 | Li2008 | V | White Rose, arXiv: J. Turbul. 9, N31; 9 authors of the published version |
| 10 | Mitchell2019 | A | see Completions |
| 11 | Pinto2022 | A | see Completions |
| 12 | Scheidgen2023 | V | JOSS 8(90):5388; first six authors in order, then et al. |
| 13 | SoilandReyes2022 | V | dblp, UvA: Data Science 5(2):97–138 |
| 14 | Takamoto2022 | A | see Completions |
| 15 | W3C2013 | A | see Completions |
| 16 | Wilkinson2016 | V | PubMed, PMC: Sci Data 3:160018 (2016) |
| 17 | Wilkinson2025 | V | DOAJ, PubMed: Sci Data 12:328 (2025) |
| 18 | Yang2024 | V | Penn State Pure: JRSE 16(5):055906; title as published |
| 19 | Akhtar2024 | A | see Completions |
| 20 | Desai2016 | V | UWE repository, RePEc: Economics Working Paper Series 1601 (2016) |
| 21 | Graham2016 | V | Penn State Pure, BL: J. Turbul. 17(2):181–215 (2016) |
| 22 | Andersen2021 | V | PMC, DOAJ: Sci Data 8:217; first ten authors in order |
| 23 | OPTIMADEProviders2026 | V | GitHub Materials-Consortia/providers-dashboard; URL live |
| 24 | CEN2018MODA | V | CEN PDF: CWA 17284, April 2018, title as cited |
| 25 | CEN2025CHADA | V | CEN PDF: CWA 17815:2025, January 2025, supersedes 17815:2021 |
| 26 | CEN2022ModGra | V | CEN PDF: CWA 17960:2022, December 2022 |
| 27 | Horsch2021OSMO | V | UCLan repository, CEUR-WS Vol-2969: FOIS 2021 Ontology Showcase; 6 authors |
| 28 | Sosnovik2019 | V | De Gruyter issue TOC: RJNAMM 34(4):215–223 |
| 29 | SosnovikTOP | A | see Completions |
| 30 | Horsch2020Semantic | C | Crossref, arXiv (see Corrections); JCED 65(3):1313–1329 |
| 31 | JHTDBChannelREADME2026 | C | JHTDB site (see Corrections) |
| 32 | Perlman2007 | V | IEEE record: SC '07, pp. 1–11 |
| 33 | NAFEMSASSESS2024 | V | NAFEMS resource page: first released edition |
| 34 | ISO25270_2026 | V | ISO page: "draft in the approval phase" (one ISO language page lists it as under publication; "draft" remains accurate) |
| 35 | NAFEMSSurrogate2026 | V | NAFEMS Metadata Focus Team page: title as cited; specification in preparation |
| 36 | QUDT2026 | V | qudt.org vocabularies: version 3.5.2, modified 22 Sep 2026 |
| 37 | CunhaSIAM2026 | C | SIAM pages (see Corrections) |
| 38 | Kirchdoerfer2016 | V | CMAME 304:81–101 |
| 39 | Bessa2017 | V | Duke Scholars: CMAME 320:633–667; 8 authors |
| 40 | Kapteyn2021 | V | Nature: Nat. Comput. Sci. 1:337–347 |
| 41 | Cicirello2024 | V | Author group page, arXiv journal-ref: J. Phys.: Conf. Ser. 2909, 012034 (RASD 2024) |
| 42 | HaywoodAlexander2024 | C | CUP, Crossref (see Corrections) |
| 43 | Huerta2023 | V | Nature PDF: Sci Data 10:487 |
| 44 | NASEM2024 | V | National Academies suggested citation; doi 10.17226/26894 |
| 45 | Schoukens2026 | V | White Rose: DCE 7, e40 (2026); 4 authors |
| 46 | NonlinearLoader2026 | V\* | 7 Dec 2026 (v37): version 1.0.1, commit f9fb388 |
| 47 | BistableXRepo | V | DataCite record (archived): title, v1.0.0, 2025, Zenodo, four creators in order |
| 48 | Norenberg2026 | V | Springer: Nonlinear Dyn 114, 22 (2026) |
| 49 | Luzi2016ESM | V | CORE PDF, GFZ: SRL 87(4):987–997 |
| 50 | Neri2012 | V | SAGE landing page: six authors in order; JIMSS 23(18):2095–2101 |
| 51 | RealVibrations2026 | V | realvibrations.nipslab.org: participatory database, NiPS Laboratory |
| 52 | Flaschel2021 | V | TU Delft repository: CMAME 381:113852 |
| 53 | Karniadakis2021 | V | Nature: Nat. Rev. Phys. 3:422–440; 6 authors |
| 54 | Lu2021DeepONet | V | Nature: Nat. Mach. Intell. 3:218–229; 5 authors |
| 55 | SoizeGhanem2016 | V | OSTI, HAL: JCP 321:242–258 |
| 56 | ESMv3 | V | INGV data citation in the ESM response (archived 5 Dec 2026): authors, title, doi 10.13127/esm.3 |
| 57 | Cianetti2026ESM25 | V | INGV ESM25 page: suggested citation matches; doi 10.13127/ai/esm25 |
| 58 | Schembera2020EngMeta | V | Inderscience: IJMSO 14(1):26–38 |
| 59 | Ohana2024Well | A | see Completions |
| 60 | HFModelCards2026 | V | Hugging Face Hub documentation: `datasets` and `base_model` fields |
| 61 | Codd1979 | V | dblp, ACM PDF: TODS 4(4):397–434 |
| 62 | Reiter1978 | V | Springer chapter page: Logic and Data Bases (Gallaire and Minker, eds), Plenum 1978, pp. 55–76 |
| 63 | Kassam2005 | V | Author PDF: SISC 26(4):1214–1233 |
| 64 | GUM2008 | V | BIPM DOI page: JCGM 100:2008, doi 10.59161/JCGM100-2008E |
| 65 | Croissant11 | V | MLCommons specification page: version 1.1, published 2026-01-29 |
| 66 | FAIR4ML2024 | V | Zenodo record 14002310: version 0.1.0, nine creators in order ("Katz, Dan") |
| 67 | NASA7009B | V | NASA standard PDF: approved 2024-03-05 |
| 68 | Evans2024 | V | RSC: Digital Discovery 3(8):1509–1533 |
| 69 | Semenova2025SMRS | C | NeurIPS 2025 proceedings (see Corrections) |
| 70 | W3C2013PROVO | V | W3C Recommendation, 30 April 2013 (verified 5 Dec 2026; editors and contributors as listed) |

## Effect on the manuscript

Only `references.bib` changed in the paper source. The rendered bibliography changes in the 13 entries above, and one in-text label changes: "W3C, 2013" becomes "Moreau and Missier, 2013", which also moves that entry in the alphabetical list. No sentence of the main text changed; the PDF stays at 20 pages. In the supplement, `code/prior_art_matrix.json` no longer calls SMRS a preprint and `code/docs/PRIOR_ART_SEARCH_PROTOCOL.md` cites the published version; no capability cell changed and the generated tables are byte-identical.

## Method and limits

Each entry was searched by title and first author; the publisher, registry or indexing pages in the results were then read for the bibliographic fields. Direct DOI resolution and the Crossref and DataCite APIs are not reachable from this workspace, so DOIs were confirmed through publisher pages, indexing services that display the DOI, and the Crossref and DataCite records archived in the October 2026 sweep. Pages that refused automated retrieval (SIAM News article pages, the ACM landing page of Mitchell et al., the NeurIPS 2025 PDF) are named above. The legacy script `code/literature_v30.py`, run only by the superseded `run_v29_checks.sh`, rewrites e31 to e30 and the Cicirello entry to an arXiv record; it is not part of the current build (`BUILD_REVIEW.sh`, `run_checks.sh`) and must not be rerun.
