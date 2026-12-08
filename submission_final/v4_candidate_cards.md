# V4 계산 후보 소재 카드

P0 123개를 검증해 고정된 대각 SC-NEVPT2 탐색 기준에 해당한 25개를 실었다. 구조 그림은 Zenodo의 SMILES를 RDKit으로 2차원에 그린 것이다. 식별자는 CSD refcode이며 구조 논문 DOI는 원본 DB에서 가져왔다. 서지 확인만으로 광물성 실측을 확인했다고 표시하지 않는다. [Zenodo 원본](https://zenodo.org/records/19548907)

## ASIHOZ

![ASIHOZ 구조](assets/molecules/ASIHOZ.png)

분자식 `C17 H14 O2 S4 Se2` · RDKit `C17H14O2S4Se2` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=ASIHOZ&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Structural study and electrical conductivity of salts based on functionalized TTF containing peripheral selenium atoms](https://doi.org/10.1039/b308514g)

대각 SC-NEVPT2에서 S₁ 2.973 eV, T₁ 2.804 eV, ΔEₛₜ 0.169 eV, f₁ 0.065099099이다. TD-DFT에서는 S₁ 3.2316 eV, T₁ 2.9627 eV, f₁ 0.0011이다.

최저 에너지 단일항 root 1, 증거 줄 618797–623723, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.065099099이다. `SHA-256 0a0797ffd8831fe1699226d356f55af1f4f86db068c89a77edfb96370615ab15`. [공식 로그](https://data-collections.psdi.ac.uk/records/saaj0-cnd35)

M06-2X 분자 들뜬상태는 미완료이며 PBE 기하 파일럿의 값을 이 후보 판정에 사용하지 않았다. f₁ 하한과의 차이는 0.01510로, 전이 대응과 방법 민감도 확인의 우선순위가 높다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## ATUSAL

![ATUSAL 구조](assets/molecules/ATUSAL.png)

분자식 `C33 H23 N5 O2` · RDKit `C33H23N5O2` · 원본 대비 추가. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=ATUSAL&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Synthesis, crystal structures of a series of novel 2, 2′:6′, 2″-terpyridine derivatives: The influences of substituents on their photophysical properties and intracellular acid organelle targeting](https://doi.org/10.1016/j.dyepig.2015.10.040)

대각 SC-NEVPT2에서 S₁ 3.117 eV, T₁ 3.031 eV, ΔEₛₜ 0.086 eV, f₁ 0.693782231이다. TD-DFT에서는 S₁ 3.7428 eV, T₁ 2.3665 eV, f₁ 0.0372이다.

최저 에너지 단일항 root 2, 증거 줄 1369697–1377092, 상태 `VERIFIED_CORRECTED`이다. 공개 f₁은 0.021510751이다. `SHA-256 b18d87af521627c4b08015d53e134dd92a94f1b1f620a3608b972fe8c6b69f79`. [공식 로그](https://data-collections.psdi.ac.uk/records/r0r52-f1t97)

구조 표기에는 형식전하가 있어 전하 상태와 매질의 적합성을 별도 확인한다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## BAQBUS

![BAQBUS 구조](assets/molecules/BAQBUS.png)

분자식 `C31 H30 N2 O6` · RDKit `C31H30N2O6` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=BAQBUS&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Molecular Diversity of the Three‐Component Reactions of N‐Benzylbenzimidazolium Salts, Aromatic Aldehydes, and Active Methylene Compounds](https://doi.org/10.1002/ejoc.201101199)

대각 SC-NEVPT2에서 S₁ 3.022 eV, T₁ 3.015 eV, ΔEₛₜ 0.007 eV, f₁ 0.055980062이다. TD-DFT에서는 S₁ 2.8313 eV, T₁ 2.7496 eV, f₁ 0.0163이다.

최저 에너지 단일항 root 1, 증거 줄 1486961–1494667, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.055980062이다. `SHA-256 b5ea42de3721a6fed2a2a20eaa63a1767d6833e9af77ab8f1d1fc0588fdeb3f9`. [공식 로그](https://data-collections.psdi.ac.uk/records/v4c0g-6fq18)

간격 경계 여유가 0.007 eV이므로 다른 계산 조건이 판정을 바꾸는지 우선 확인할 수 있다. f₁ 하한과의 차이는 0.00598로, 전이 대응과 방법 민감도 확인의 우선순위가 높다. 구조 표기에는 형식전하가 있어 전하 상태와 매질의 적합성을 별도 확인한다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## BIXMIG

![BIXMIG 구조](assets/molecules/BIXMIG.png)

분자식 `C10 H6 N2 O4` · RDKit `C10H6N2O4` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=BIXMIG&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Synthesis and solid-state supramolecular chemistry of a series of pyridinium-derived zwitterions](https://doi.org/10.1039/C4NJ00281D)

대각 SC-NEVPT2에서 S₁ 2.892 eV, T₁ 2.705 eV, ΔEₛₜ 0.187 eV, f₁ 0.239701949이다. TD-DFT에서는 S₁ 2.1421 eV, T₁ 2.0300 eV, f₁ 0.0003이다.

최저 에너지 단일항 root 1, 증거 줄 200106–203179, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.239701949이다. `SHA-256 f6140aa05d008edfebc10f2684387d6a65d4c17926e39844e60bf94f0fa9d7d8`. [공식 로그](https://data-collections.psdi.ac.uk/records/h5q5x-tcs25)

간격 경계 여유가 0.013 eV이므로 다른 계산 조건이 판정을 바꾸는지 우선 확인할 수 있다. 구조 표기에는 형식전하가 있어 전하 상태와 매질의 적합성을 별도 확인한다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## BUSFIE

![BUSFIE 구조](assets/molecules/BUSFIE.png)

분자식 `C22 H21 P1` · RDKit `C22H21P` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=BUSFIE&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Reindarstellung, NMR‐Spektren und Kristallstruktur von Triphenylphosphonium‐cyclobutylid, (C6H5)3PC[CH2]3](https://doi.org/10.1002/cber.19831160611)

대각 SC-NEVPT2에서 S₁ 3.028 eV, T₁ 2.974 eV, ΔEₛₜ 0.054 eV, f₁ 0.080034254이다. TD-DFT에서는 S₁ 2.9964 eV, T₁ 2.7907 eV, f₁ 0.0061이다.

최저 에너지 단일항 root 1, 증거 줄 601102–606081, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.080034254이다. `SHA-256 08001f711ab92d8dc832b6111c78b43e7a34bc6bbfcb7a67eb2f26186a30367a`. [공식 로그](https://data-collections.psdi.ac.uk/records/wqnbw-cy211)

실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## DARTAS

![DARTAS 구조](assets/molecules/DARTAS.png)

분자식 `C18 H16 N2 S6` · RDKit `C18H16N2S6` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=DARTAS&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Synthesis and Electrochemical and Photophysical Studies of Tetrathiafulvalene-Annulated Phthalocyanines](https://doi.org/10.1021/jo0501801)

대각 SC-NEVPT2에서 S₁ 2.945 eV, T₁ 2.787 eV, ΔEₛₜ 0.158 eV, f₁ 0.062106178이다. TD-DFT에서는 S₁ 2.9176 eV, T₁ 2.6638 eV, f₁ 0.0008이다.

최저 에너지 단일항 root 1, 증거 줄 674935–680091, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.062106178이다. `SHA-256 3c6de262e6d23e2242fb653803e9d8cd99c9554412e481eca87e62e32d7a4ba4`. [공식 로그](https://data-collections.psdi.ac.uk/records/66mp0-zab07)

f₁ 하한과의 차이는 0.01211로, 전이 대응과 방법 민감도 확인의 우선순위가 높다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## DUXXID

![DUXXID 구조](assets/molecules/DUXXID.png)

분자식 `C16 H13 Cl1 N4 O4` · RDKit `C16H13ClN4O4` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=DUXXID&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [583 pigment yellow GG, a mixed crystal of α-(4-chloro-2-nitrophenylhydrazono)acetoacetanilide (CI pigment yellow 6) and α-(2-nitrophenylhydrazono)acetoacetanilide (α-CI pigment yellow 5)](https://doi.org/10.1107/S010827018609145X)

대각 SC-NEVPT2에서 S₁ 3.078 eV, T₁ 2.942 eV, ΔEₛₜ 0.136 eV, f₁ 0.692521223이다. TD-DFT에서는 S₁ 3.5904 eV, T₁ 2.4879 eV, f₁ 0.0014이다.

최저 에너지 단일항 root 1, 증거 줄 533779–538551, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.692521223이다. `SHA-256 eee36b6f16fe718d02ed36958140164cabc2f23e069c8baff98f3ae06efa94a4`. [공식 로그](https://data-collections.psdi.ac.uk/records/ekbva-mht57)

구조 표기에는 형식전하가 있어 전하 상태와 매질의 적합성을 별도 확인한다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## FEVXOW

![FEVXOW 구조](assets/molecules/FEVXOW.png)

분자식 `C16 H14 O2 S8` · RDKit `C16H14O2S8` · 원본 대비 추가. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=FEVXOW&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [An aryl-fused redox-active tetrathiafulvalene with enhanced mixed-valence and radical-cation dimer stabilities](https://doi.org/10.1039/C8OB00415C)

대각 SC-NEVPT2에서 S₁ 2.807 eV, T₁ 2.699 eV, ΔEₛₜ 0.108 eV, f₁ 0.057431707이다. TD-DFT에서는 S₁ 3.1712 eV, T₁ 2.9247 eV, f₁ 0.0003이다.

최저 에너지 단일항 root 2, 증거 줄 663594–668653, 상태 `VERIFIED_CORRECTED`이다. 공개 f₁은 0.019901938이다. `SHA-256 3f702d81cd9a2b84badfc1c3e0461535fa3e7bcc025cef029a340997545f05bd`. [공식 로그](https://data-collections.psdi.ac.uk/records/e58w1-p0n13)

f₁ 하한과의 차이는 0.00743로, 전이 대응과 방법 민감도 확인의 우선순위가 높다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## GATXEH

![GATXEH 구조](assets/molecules/GATXEH.png)

분자식 `C46 H32 N2 S2` · RDKit `C46H32N2S2` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=GATXEH&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Heteroacene Synthesis through C−S Cross‐Coupling/5‐endo‐dig Cyclization](https://doi.org/10.1002/chem.201603737)

대각 SC-NEVPT2에서 S₁ 3.011 eV, T₁ 2.813 eV, ΔEₛₜ 0.198 eV, f₁ 1.625589436이다. TD-DFT에서는 S₁ 3.4940 eV, T₁ 2.5529 eV, f₁ 2.3703이다.

최저 에너지 단일항 root 1, 증거 줄 2255539–2264909, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 1.625589436이다. `SHA-256 5ee8a99a4301438eae38f1a268b8ec67c46f452b50f2d26dfca7ff3a5599b40e`. [공식 로그](https://data-collections.psdi.ac.uk/records/j82yp-k7593)

간격 경계 여유가 0.002 eV이므로 다른 계산 조건이 판정을 바꾸는지 우선 확인할 수 있다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## HICZEB

![HICZEB 구조](assets/molecules/HICZEB.png)

분자식 `C20 H17 Br1 N4 O4` · RDKit `C20H17BrN4O4` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=HICZEB&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Catalytic Asymmetric Synthesis of 3,4-Disubstituted Cyclohexadiene Carbaldehydes: Formal Total Synthesis of Cyclobakuchiols A and C](https://doi.org/10.1021/acs.orglett.8b01667)

대각 SC-NEVPT2에서 S₁ 3.004 eV, T₁ 2.957 eV, ΔEₛₜ 0.047 eV, f₁ 0.218775432이다. TD-DFT에서는 S₁ 3.7368 eV, T₁ 2.3469 eV, f₁ 0.0212이다.

최저 에너지 단일항 root 1, 증거 줄 756756–762304, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.218775432이다. `SHA-256 41452a8a21bbc113e799347caace913996780c5beac4a5404ffbc9864f292194`. [공식 로그](https://data-collections.psdi.ac.uk/records/7591e-p7p10)

구조 표기에는 형식전하가 있어 전하 상태와 매질의 적합성을 별도 확인한다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## JEFKUB

![JEFKUB 구조](assets/molecules/JEFKUB.png)

분자식 `C28 H34 N1 P1` · RDKit `C28H34NP` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=JEFKUB&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Synthesis of Transient and Stable C-Amino Phosphorus Ylides and Their Fragmentation into Transient and Stable Carbenes](https://doi.org/10.1021/ja055863c)

대각 SC-NEVPT2에서 S₁ 3.097 eV, T₁ 2.959 eV, ΔEₛₜ 0.138 eV, f₁ 0.068786273이다. TD-DFT에서는 S₁ 2.9872 eV, T₁ 2.7866 eV, f₁ 0.0143이다.

최저 에너지 단일항 root 1, 증거 줄 1144800–1151640, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.068786273이다. `SHA-256 5803c3d8241846afb49c5026b46f608b1d01d0a880f8b33ac2728772395fda70`. [공식 로그](https://data-collections.psdi.ac.uk/records/vww4b-e6y47)

f₁ 하한과의 차이는 0.01879로, 전이 대응과 방법 민감도 확인의 우선순위가 높다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## KOLLEE

![KOLLEE 구조](assets/molecules/KOLLEE.png)

분자식 `C30 H12 F8 S8` · RDKit `C30H12F8S8` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=KOLLEE&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Decorating Tetrathiafulvalene (TTF) with Fluorinated Phenyls through Sulfur Bridges: Facile Synthesis, Properties, and Aggregation through Fluorine Interactions](https://doi.org/10.1002/chem.201402327)

대각 SC-NEVPT2에서 S₁ 3.020 eV, T₁ 2.933 eV, ΔEₛₜ 0.087 eV, f₁ 0.417300039이다. TD-DFT에서는 S₁ 2.6559 eV, T₁ 2.4334 eV, f₁ 0.0018이다.

최저 에너지 단일항 root 1, 증거 줄 1548801–1556405, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.417300039이다. `SHA-256 a15eb1de4a2c4ff911b8af8f7ee650112ff0a264acc95907e24baa70287b5b1d`. [공식 로그](https://data-collections.psdi.ac.uk/records/rn6kr-74e84)

실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## LOBSAY

![LOBSAY 구조](assets/molecules/LOBSAY.png)

분자식 `C13 H11 N3 Se1` · RDKit `C13H11N3Se` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=LOBSAY&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Three-component reaction of imidazoles, cyanophenylacetylene, and chalcogens: stereoselective synthesis of 3-alkenyl-2-imidazolethiones and -selones](https://doi.org/10.1016/j.tet.2013.10.094)

대각 SC-NEVPT2에서 S₁ 2.903 eV, T₁ 2.854 eV, ΔEₛₜ 0.049 eV, f₁ 0.073169278이다. TD-DFT에서는 S₁ 2.8186 eV, T₁ 2.7459 eV, f₁ 0.0039이다.

최저 에너지 단일항 root 1, 증거 줄 287685–291244, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.073169278이다. `SHA-256 7b9dd25f2e452acc5c439c6cad676cbf35e88bdb8bf62b3e328d1e1a768d3ca1`. [공식 로그](https://data-collections.psdi.ac.uk/records/31r72-a5355)

f₁ 하한과의 차이는 0.02317로, 전이 대응과 방법 민감도 확인의 우선순위가 높다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## NOFRUX

![NOFRUX 구조](assets/molecules/NOFRUX.png)

분자식 `C48 H28 N2` · RDKit `C48H28N2` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=NOFRUX&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Formation of One‐Dimensional Helical Columns and Excimerlike Excited States by Racemic Quinoxaline‐Fused [7]Carbohelicenes in the Crystal](https://doi.org/10.1002/chem.201402426)

대각 SC-NEVPT2에서 S₁ 2.999 eV, T₁ 2.849 eV, ΔEₛₜ 0.150 eV, f₁ 0.677311362이다. TD-DFT에서는 S₁ 3.3382 eV, T₁ 2.4326 eV, f₁ 0.0351이다.

최저 에너지 단일항 root 2, 증거 줄 2107739–2116811, 상태 `VERIFIED_CORRECTED`이다. 공개 f₁은 0.072605492이다. `SHA-256 74be895eed98986a7b466da4ebe5356dbab0f58881d1ae9c4b22c65b7216ab8a`. [공식 로그](https://data-collections.psdi.ac.uk/records/35z2j-vg637)

실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## OKUTUK

![OKUTUK 구조](assets/molecules/OKUTUK.png)

분자식 `C19 H18 N2 O3` · RDKit `C19H18N2O3` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=OKUTUK&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [X-ray, DFT, FTIR and NMR structural study of 2,3-dihydro-2-(R-phenylacylidene)-1,3,3-trimethyl-1H-indole](https://doi.org/10.1016/j.molstruc.2010.12.001)

대각 SC-NEVPT2에서 S₁ 3.074 eV, T₁ 2.912 eV, ΔEₛₜ 0.162 eV, f₁ 0.429185869이다. TD-DFT에서는 S₁ 3.5861 eV, T₁ 2.2855 eV, f₁ 0.0005이다.

최저 에너지 단일항 root 1, 증거 줄 569799–574745, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.429185869이다. `SHA-256 75dadd67cfebbcaa0749ec6717f3b7b35607164af05d5adf1053588c0723ceed`. [공식 로그](https://data-collections.psdi.ac.uk/records/w3s7f-kfz52)

구조 표기에는 형식전하가 있어 전하 상태와 매질의 적합성을 별도 확인한다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## QIBKER

![QIBKER 구조](assets/molecules/QIBKER.png)

분자식 `C13 H11 N1 S6` · RDKit `C13H11NS6` · 원본 대비 추가. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=QIBKER&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Synthesis of 2,3-dimethylthio-6-pyridyl tetrathiafulvalene: a precursor for a new system involving a direct linkage between a strong donor (D) and a strong acceptor (A)](https://doi.org/10.1016/S0040-4039(00)02269-3)

대각 SC-NEVPT2에서 S₁ 2.716 eV, T₁ 2.644 eV, ΔEₛₜ 0.072 eV, f₁ 0.073378726이다. TD-DFT에서는 S₁ 2.7945 eV, T₁ 2.5291 eV, f₁ 0.0028이다.

최저 에너지 단일항 root 2, 증거 줄 399911–403956, 상태 `VERIFIED_CORRECTED`이다. 공개 f₁은 0.012313863이다. `SHA-256 ffd292573c9c483746b2dec77f91971917f708064db85df07bf5c24bc9c5c566`. [공식 로그](https://data-collections.psdi.ac.uk/records/t9g3q-awv64)

근접한 두 단일항 중 root 2가 최저이다. 별도 QD-NEVPT2의 최저 에너지는 2.678 eV여서 해당 색 창을 벗어난다. f₁ 하한과의 차이는 0.02338로, 전이 대응과 방법 민감도 확인의 우선순위가 높다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## QIHFAQ

![QIHFAQ 구조](assets/molecules/QIHFAQ.png)

분자식 `C34 H52 Cl1 N3 Si2` · RDKit `C34H52ClN3Si2` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=QIHFAQ&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Metal-Free, Stereospecific Bis-Silylation of Functionalized Alkynes with NHC-Supported Silylaminosilylene](https://doi.org/10.1021/om3009958)

대각 SC-NEVPT2에서 S₁ 3.185 eV, T₁ 3.137 eV, ΔEₛₜ 0.048 eV, f₁ 0.074711208이다. TD-DFT에서는 S₁ 3.5182 eV, T₁ 3.3473 eV, f₁ 0.0035이다.

최저 에너지 단일항 root 1, 증거 줄 2229453–2238874, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.074711208이다. `SHA-256 3e883890b447fbd80c78792a26b6b5f3f32bada2cab5dda0ece56f9e3041677f`. [공식 로그](https://data-collections.psdi.ac.uk/records/9vxfv-36t78)

M06-2X 분자 들뜬상태는 미완료이며 PBE 기하 파일럿의 값을 이 후보 판정에 사용하지 않았다. f₁ 하한과의 차이는 0.02471로, 전이 대응과 방법 민감도 확인의 우선순위가 높다. 구조 표기에는 형식전하가 있어 전하 상태와 매질의 적합성을 별도 확인한다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## QQQAWY01

![QQQAWY01 구조](assets/molecules/QQQAWY01.png)

분자식 `C21 H21 P1` · RDKit `C21H21P` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=QQQAWY01&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Application of the Donor–Acceptor Concept to Intercept Low Oxidation State Group 14 Element Hydrides using a Wittig Reagent as a Lewis Base](https://doi.org/10.1021/ic501265k)

대각 SC-NEVPT2에서 S₁ 3.008 eV, T₁ 2.954 eV, ΔEₛₜ 0.054 eV, f₁ 0.098396115이다. TD-DFT에서는 S₁ 2.6752 eV, T₁ 2.5646 eV, f₁ 0.0015이다.

최저 에너지 단일항 root 1, 증거 줄 564773–569680, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.098396115이다. `SHA-256 2d1adcf8ee67095024c801f96bf0d60e0239a008d9a6e9c334827eeb2b18da98`. [공식 로그](https://data-collections.psdi.ac.uk/records/q8hg4-jn498)

실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## REDLUI

![REDLUI 구조](assets/molecules/REDLUI.png)

분자식 `C32 H44 N2 S6` · RDKit `C32H44N2S6` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=REDLUI&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Synthesis of tetrathiafulvalene-annulated phthalocyanines](https://doi.org/10.1016/j.tet.2006.01.098)

대각 SC-NEVPT2에서 S₁ 2.930 eV, T₁ 2.783 eV, ΔEₛₜ 0.147 eV, f₁ 0.060937209이다. TD-DFT에서는 S₁ 2.9905 eV, T₁ 2.7235 eV, f₁ 0.0005이다.

최저 에너지 단일항 root 1, 증거 줄 2035705–2044628, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.060937209이다. `SHA-256 36fb776430bde4bb089855948d6cee8191a7ad797a9711b6521ff3c2998a3d89`. [공식 로그](https://data-collections.psdi.ac.uk/records/dgqcf-vey75)

f₁ 하한과의 차이는 0.01094로, 전이 대응과 방법 민감도 확인의 우선순위가 높다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## SAJQUP

![SAJQUP 구조](assets/molecules/SAJQUP.png)

분자식 `C7 H7 N1 O2` · RDKit `C7H7NO2` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=SAJQUP&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Electrostatic Interactions and Conformations of Zwitterionic Pyridinium Alkanoates](https://doi.org/10.1021/jo9720694)

대각 SC-NEVPT2에서 S₁ 3.108 eV, T₁ 3.048 eV, ΔEₛₜ 0.060 eV, f₁ 0.474124522이다. TD-DFT에서는 S₁ 2.6816 eV, T₁ 2.5897 eV, f₁ 0.0004이다.

최저 에너지 단일항 root 2, 증거 줄 103066–105389, 상태 `VERIFIED_CORRECTED`이다. 공개 f₁은 0.134889955이다. `SHA-256 7c8e7639c1275e51d9dce83a7ff12f907952a4e2215e65fb8d31a1ba08313786`. [공식 로그](https://data-collections.psdi.ac.uk/records/wmk2g-ek742)

구조 표기에는 형식전하가 있어 전하 상태와 매질의 적합성을 별도 확인한다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## SODWOX10

![SODWOX10 구조](assets/molecules/SODWOX10.png)

분자식 `C14 H16 S8` · RDKit `C14H16S8` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=SODWOX10&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Structure of bis(butylenedithio)tetrathiafulvalene: an organic π-donor molecule](https://doi.org/10.1107/S0108270191009046)

대각 SC-NEVPT2에서 S₁ 3.130 eV, T₁ 3.033 eV, ΔEₛₜ 0.097 eV, f₁ 0.062380733이다. TD-DFT에서는 S₁ 2.9388 eV, T₁ 2.6962 eV, f₁ 0.0006이다.

최저 에너지 단일항 root 1, 증거 줄 556192–560906, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.062380733이다. `SHA-256 08d1a2dbff2544a58575a036214af1eab1fb33b32f9b52501763a4868e0ee93c`. [공식 로그](https://data-collections.psdi.ac.uk/records/gvj61-zdm19)

f₁ 하한과의 차이는 0.01238로, 전이 대응과 방법 민감도 확인의 우선순위가 높다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## TUWPOS

![TUWPOS 구조](assets/molecules/TUWPOS.png)

분자식 `C42 H43 N1 O4 P2` · RDKit `C42H43NO4P2` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=TUWPOS&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Fine Tuning of the Substituents on the N-Geminal Phosphorus/Silicon-Based Lewis Pairs for the Synthesis of Z-Type Silyliminophosphoranylalkenes](https://doi.org/10.1021/om501288t)

대각 SC-NEVPT2에서 S₁ 3.146 eV, T₁ 3.127 eV, ΔEₛₜ 0.019 eV, f₁ 0.312466137이다. TD-DFT에서는 S₁ 3.2421 eV, T₁ 2.9794 eV, f₁ 0.0471이다.

최저 에너지 단일항 root 1, 증거 줄 2539983–2549908, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.312466137이다. `SHA-256 c29ba564cb2074d70b1db90e438e077be850e67f1aa6b9e6cb93ce179ea1723e`. [공식 로그](https://data-collections.psdi.ac.uk/records/vv7ya-7nx68)

간격 경계 여유가 0.019 eV이므로 다른 계산 조건이 판정을 바꾸는지 우선 확인할 수 있다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## WOKPIX

![WOKPIX 구조](assets/molecules/WOKPIX.png)

분자식 `C32 H24 N10 S8` · RDKit `C32H24N10S8` · 원본 대비 추가. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=WOKPIX&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Unprecedented Sensitization of Visible and Near‐Infrared Lanthanide Luminescence by Using a Tetrathiafulvalene‐Based Chromophore](https://doi.org/10.1002/asia.201402385)

대각 SC-NEVPT2에서 S₁ 2.733 eV, T₁ 2.690 eV, ΔEₛₜ 0.043 eV, f₁ 0.057841675이다. TD-DFT에서는 S₁ 2.7483 eV, T₁ 2.5286 eV, f₁ 0.0009이다.

최저 에너지 단일항 root 2, 증거 줄 2129006–2137927, 상태 `VERIFIED_CORRECTED`이다. 공개 f₁은 0.012764790이다. `SHA-256 facdeb85c9359e492c543e0af0e6b751420690a44269b2c54b306709c22814dc`. [공식 로그](https://data-collections.psdi.ac.uk/records/jxsgc-6mq26)

f₁ 하한과의 차이는 0.00784로, 전이 대응과 방법 민감도 확인의 우선순위가 높다. 실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## YURQAF

![YURQAF 구조](assets/molecules/YURQAF.png)

분자식 `C32 H52 N2 O4 S1 Si2` · RDKit `C32H52N2O4SSi2` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=YURQAF&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [Hybrid [5]Radialenes with Bispyrroloheteroles: New Electron‐Donating Units](https://doi.org/10.1002/chem.201501822)

대각 SC-NEVPT2에서 S₁ 3.096 eV, T₁ 2.931 eV, ΔEₛₜ 0.165 eV, f₁ 0.144170095이다. TD-DFT에서는 S₁ 2.8611 eV, T₁ 2.6179 eV, f₁ 0.0187이다.

최저 에너지 단일항 root 1, 증거 줄 2290245–2299815, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.144170095이다. `SHA-256 d1d22edc571c0e57f509b3883477d6851871e9e868c030890a9f1e0f4c1e1764`. [공식 로그](https://data-collections.psdi.ac.uk/records/fbh3b-n7q77)

실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.

## ZOYQIN

![ZOYQIN 구조](assets/molecules/ZOYQIN.png)

분자식 `C24 H23 N1 O10 S2` · RDKit `C24H23NO10S2` · 원본 대비 유지. [CSD 구조](https://www.ccdc.cam.ac.uk/structures/Search?Ccdcid=ZOYQIN&DatabaseToSearch=Published)

구조 논문은 Crossref DOI·제목 일치 상태다. [An unexpected [2+2]-cycloaddition reaction of 4-methyldithieno-[3,4-b:3′,2′-d]pyridinium iodide with dimethyl acetylenedicarboxylate](https://doi.org/10.1016/0040-4020(95)00789-B)

대각 SC-NEVPT2에서 S₁ 2.965 eV, T₁ 2.818 eV, ΔEₛₜ 0.147 eV, f₁ 0.253435646이다. TD-DFT에서는 S₁ 3.2254 eV, T₁ 3.1508 eV, f₁ 0.0049이다.

최저 에너지 단일항 root 1, 증거 줄 1241014–1248063, 상태 `VERIFIED_ORIGINAL`이다. 공개 f₁은 0.253435646이다. `SHA-256 7ee652e9bfeb7ca2c762c521b250742698a195be8be68303cd1333da9db0d082`. [공식 로그](https://data-collections.psdi.ac.uk/records/sf3w3-zgp56)

실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.
