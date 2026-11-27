# 핵심 논문 10편의 방법·그림·표 검토

열람한 구간과 보충자료 상태를 항목마다 표시했다. 연구자의 직접 검토는 별도로 기록한다.

## P02 Revealing the spin–vibronic coupling mechanism of thermally activated delayed fluorescence

- 확인 구간은 Fig. 1, 4, 6, Eq. 3, 분광 측정 Methods이다.
- 연구에 반영할 내용은 다음과 같다. 국소 삼중항과 CT 상태의 공명 조건이 역계간전이에 영향을 줬다. ΔEₛₜ 단일값으로 RISC나 지연 형광 효율을 환산하지 않는 근거다.
- 보충자료 상태는 다음과 같다. 보충자료 링크 확인. 세부 내용 미검토.
- [원문](https://www.nature.com/articles/ncomms13680.pdf)

## P04 A multireference excited state database for correlation-aware screening of organic semiconductors in excitonic energy-materials discovery

- 확인 구간은 Methods §2.1–2.2, Fig. 7–8, Results §3.4.1이다.
- 연구에 반영할 내용은 다음과 같다. B3LYP/6-31G* 기하와 (8,8)/def2-TZVPP 다중참조 프로토콜을 확인했다. 0<ΔEₛₜ<0.25 eV와 f₁>0.03 또는 >0.05를 적용해 원저의 6개 건수를 재현했다. §2.1의 f₂−5f₁>0.250과 PSDI 메타데이터의 >0.350은 기록상 상충한다.
- 보충자료 상태는 다음과 같다. 출판사 보충자료 URL 시도 결과 404. 원문은 기관 저장소 출판본 사용.
- [원문](https://strathprints.strath.ac.uk/97072/7/Zollner-Nematiaram-JMCA-2026-A-multireference-excited-state-database-for-correlation-aware-screening-of-organic-semiconductors.pdf)

## P10 Organic materials repurposing, a data set for theoretical predictions of new applications for existing compounds

- 확인 구간은 Methods, Data Records, Technical Validation, Table 1 및 선별 그림이다.
- 연구에 반영할 내용은 다음과 같다. 48,182개 CSD 유기 반도체 TD-DFT 자료와 물성 열의 정의를 검토했다. 부모 모집단에는 이미 결정화와 선별 과정에 따른 제한이 있다. 짝 데이터와는 별도 분모로 보고한다.
- 보충자료 상태는 다음과 같다. 데이터 및 코드 링크를 확인했다.
- [원문](https://pmc.ncbi.nlm.nih.gov/articles/PMC8844419/)

## P11 A database of thermally activated delayed fluorescent molecules auto-generated from scientific literature with ChemDataExtractor

- 확인 구간은 Methods, Data Records, Fig. 3, Table 2이다.
- 연구에 반영할 내용은 다음과 같다. 전체 25,482 레코드와 9,820 화합물, SMILES가 연결된 5,349 레코드와 1,318 고유 구조를 구분했다. 자동 추출 실험 값은 조건과 원문 확인을 거쳐 별도 검증에 활용한다.
- 보충자료 상태는 다음과 같다. Figshare 원자료 링크 확인. 이번 실행에서는 조건별 레코드 전수 감사 전.
- [원문](https://pmc.ncbi.nlm.nih.gov/articles/PMC10794197/)

## P19 MoleculeNet: a benchmark for molecular machine learning

- 확인 구간은 Methods의 Dataset splitting, Fig. 2, Table 1이다.
- 연구에 반영할 내용은 다음과 같다. 화학 데이터에 여러 분할 방식을 제시한 벤치마크다. 본 연구는 동일 구조와 골격 누출 검사를 재현 기록에 포함하고 원전과 다른 분할 비율을 명시한다.
- 보충자료 상태는 다음과 같다. 온라인 SI 1절 모델 학습과 설정을 확인했다. https://www.rsc.org/suppdata/c7/sc/c7sc02664a/c7sc02664a1.pdf
- [원문](https://pmc.ncbi.nlm.nih.gov/articles/PMC5868307/)

## P16 Enhancing the prediction of TADF emitter properties using Δ-machine learning: A hybrid semi-empirical and deep tensor neural network approach

- 확인 구간은 Computational methods, Figs. 2–5, Table I이다.
- 연구에 반영할 내용은 다음과 같다. PPP+CIS 값을 잔차 학습으로 보완해 TADF 여기 물성을 개선하는 설계를 이미 제시했다. 기존 TADF Δ-ML의 선례이며 이번 TD-DFT/SC-NEVPT2와 참조 프로토콜이 다르다.
- 보충자료 상태는 다음과 같다. 저자 공개 원문 PDF를 확보했다. 보충자료 내용 미검토.
- [원문](https://anirban.people.iitgn.ac.in/docs/pubs/jcp2025.pdf)

## P17 Physics-guided machine learning of excited-state properties for the design of high-performance TADF emitters

- 확인 구간은 계산 및 모델 방법, Table 1, 후보 선별 결과이다.
- 연구에 반영할 내용은 다음과 같다. 물리 설명자를 활용해 간격과 전이 세기를 예측하고 출처가 다른 실험 화합물로 비교했다. 이번에는 동일한 잠금 분할에서 물성별 오차와 후보 회수를 함께 검증한다.
- 보충자료 상태는 다음과 같다. 온라인 SI Table S1과 기준별 모델 계수 일부를 확인했다. https://www.rsc.org/suppdata/d5/ta/d5ta03374h/d5ta03374h1.pdf
- [원문](https://anirban.people.iitgn.ac.in/docs/pubs/jmca2025.pdf)

## P18 Synthesis and characterization of machine learning designed TADF molecules

- 확인 구간은 Methods, Figs. 4–8, Tables 1–2이다.
- 연구에 반영할 내용은 다음과 같다. ML로 설계한 mol_12·mol_16을 합성하고 용액별 PL을 측정했다. 계산 간격과 PLQY가 다른 방향으로 움직일 수 있어 물성 정의와 환경을 분리한다.
- 보충자료 상태는 다음과 같다. 본문의 보충 DOCX 링크를 확인했다. 파일 내용 미검토.
- [원문](https://pmc.ncbi.nlm.nih.gov/articles/PMC11648113/)

## P38 Artificial design of organic emitters via a genetic algorithm enhanced by a deep neural network

- 확인 구간은 Computational methods, Virtual screening, Lead validation, 후보 비교 표이다.
- 연구에 반영할 내용은 다음과 같다. 탐색과 생성에 쓴 양자화학 수준을 바꿔 SOS-ADC(2)로 일부 INVEST 후보를 재검토했다. 장기 생성 모델의 상위 후보를 독립 조건에서 확인할 근거다.
- 보충자료 상태는 다음과 같다. 본문 보충자료 태그 확인. 파일 내용 미검토.
- [원문](https://pmc.ncbi.nlm.nih.gov/articles/PMC10866360/)

## P25 Late-stage direct double borylation of B/N-based multi-resonance framework enables high-performance ultra-narrowband deep-blue organic light-emitting diodes

- 확인 구간은 Molecular design, Methods, Fig. 4, Tables 1–2이다.
- 연구에 반영할 내용은 다음과 같다. ν-DABNA-M-B-Mes의 PMMA 1 wt% 도핑막 광발광과 소자 데이터의 조건을 구분했다. 문헌 사례로서 계산 기준만으로 부여한 이번 CCDC 후보와 별도 근거를 가진다.
- 보충자료 상태는 다음과 같다. 본문에 SI와 Source Data 링크가 포함됐다. 파일 내용 미검토.
- [원문](https://pmc.ncbi.nlm.nih.gov/articles/PMC12501214/)
