# 청색 TADF 후보 선별에서 계산 프로토콜 보정의 효과와 한계

BlueOLED-Design Term Paper 초고 · 2026년 11월 27일 · 제출 기한 2026년 12월 10일

## 초록

청색 TADF 발광 분자 탐색에 필요한 단일항–삼중항 에너지 차이, 여기 에너지와 광학 전이 세기를 비교했다. Zenodo, Liverpool, PSDI 원본의 CCDC 식별자와 분자 구조를 대조해 공통 1,581개 분자를 확인했다. 개발용 1,223개와 골격 홀드아웃 358개를 고정했다. TD-DFT 간격의 선형 보정은 SC-NEVPT2 대비 MAE를 0.386 eV에서 0.282 eV로 줄였다. 세 물성 비교에서는 모든 기본 모델이 참조 후보 2개를 놓쳤다. 계산 간격 보정과 후보 회수는 별도 지표로 평가해야 한다.

## 연구 문제와 선행 근거

값이 작은 단일항–삼중항 간격은 TADF 설계에서 다루는 물성 중 하나다. 열에 의한 역계간전이와 발광 특성은 전자 상태 성격, 진동 결합, 환경의 영향을 받는다. 전이 세기와 수직 S₁ 에너지를 간격과 함께 살피되 소자 성능과는 구분해 해석한다. 실험 선행 사례로 Hao 등이 PMMA 1 wt% 도핑막에서 조사한 ν-DABNA-M-B-Mes를 검토했다. 이 사례는 구조 설계가 실제 광물성 측정으로 이어지는 근거다. [TADF 메커니즘](https://www.nature.com/articles/ncomms13680) · [청색 MR-TADF 사례](https://pmc.ncbi.nlm.nih.gov/articles/PMC12501214/)

원저는 다중참조 계산이 선별 결과를 바꿀 수 있음을 보고했고, 선행 Δ-ML은 PPP+CIS와 구조 기반 학습을 결합했다. 본 연구는 같은 분자들의 TD-DFT와 SC-NEVPT2 간격에 대해 고정 골격에서의 기본 보정 오차와 후보 회수를 함께 검증한다. 문헌 검색에 TADF·MR-TADF, 청색 OLED, TD-DFT·NEVPT2, 분자 분할과 Δ-learning을 사용했다. DOI를 검증한 45편의 조건과 읽기 범위를 부록에 연결했다. [다중참조 원전](https://strathprints.strath.ac.uk/97072/) · [TADF Δ-ML 선례](https://anirban.people.iitgn.ac.in/docs/pubs/jcp2025.pdf) · [문헌 목록](literature/literature_matrix.csv)

## 데이터와 검증 설계

Zenodo v1의 1,581행과 PSDI v3의 1,581행은 동일 CCDC ID와 구조를 갖는다. 공통 12개 물성 열이 사전 허용 오차 안에서 일치했다. Liverpool 48,182행 가운데 47,327개 고유 연결 분자가 부모 선별을 위한 유효 S₁·T₁·f₁을 갖는다. 참조 표본과 부모의 TD-DFT f₁ 중앙값은 각각 0.0032와 0.0291로 달랐다. 결과 해석에 모집단 선택 편향을 고려한다. 유기 발광분자 DB의 과제 인정 여부는 교수님 확인 대기다. [부모 DB 원전](https://pmc.ncbi.nlm.nih.gov/articles/PMC8844419/) · [데이터 감사](../results/data_audit.json) · [분포 비교](../results/parent_vs_paired_distribution.csv)

동일 분자의 반복 행을 보존하고 필요한 물성이 유효한 연결성 그룹에서 가장 앞선 CCDC ID를 대표로 사용했다. 동일 연결성 및 Bemis–Murcko 골격을 같은 그룹에 묶었다. 비고리 분자는 Morgan 지문과 Tanimoto 0.80 이상의 연결 성분을 사용했다. 그룹 분할 시드 42를 고정했다. M0는 기존 TD-DFT 간격, M1은 개발 평균 잔차 보정, M2는 개발 표본에서 적합한 OLS 보정이다. M2는 TD-DFT를 입력으로 사용한다. SC-NEVPT2를 계산 참조로 두고 기하와 전자구조 방법의 차이를 포괄해 해석한다. [고정된 분석 조건](../results/analysis_lock.json) · [골격 분할 선례](https://pmc.ncbi.nlm.nih.gov/articles/PMC5868307/)

## 첫 실행 결과

| 모델 | MAE(eV) | RMSE(eV) | 편향(eV) | 간격 기준 Precision | Recall | 놓친 참조 후보 |
|---|---:|---:|---:|---:|---:|---:|
| M0 | 0.386 | 0.509 | +0.167 | 39.1% | 30.6% | 77 |
| M1 | 0.344 | 0.485 | −0.058 | 76.9% | 54.1% | 51 |
| M2 | 0.282 | 0.414 | −0.038 | 42.1% | 40.5% | 66 |

평가 표본 358개에서 M2가 가장 작은 MAE를 보였다. M1은 고정 간격 기준의 참조 후보 111개 중 60개를 회수해 M2의 45개보다 많았다. 고정된 전체 기준은 0≤ΔEₛₜ≤0.20 eV, 수직 S₁ 2.7–3.2 eV, f₁≥0.05였다. S₁과 f₁을 TD-DFT 값으로 유지한 혼합 선별에서 양성 예측은 모두 0개였다. 평가 참조의 양성 2개에서 TD-DFT S₁과 f₁이 모두 기준을 벗어났다. [오차표](../results/model_metrics.csv) · [후보 회수](../results/candidate_recovery.csv) · [결과 그림](../results/figures/scaffold_calibration.png)

전체 짝 데이터의 기술 분석에서는 SC-NEVPT2만 23개를 통과시켰다. 부모 DB에서는 GITWEO, MUKJOR, VUYYIA가 TD-DFT 기준을 통과했다. 이 결과는 계산 조건이 지정된 우선 검토 표본이다. 음의 간격을 가진 분자는 일반 탐색과 별도의 INVEST 관련 표에 보존했다. 원저의 자체 간격·전이 기준으로는 6개 공개 건수를 모두 재현했다. 논문 Methods와 PSDI 메타데이터가 기록한 부모 선정 기준 f₂−5f₁에는 >0.250과 >0.350의 차이가 남는다. [계산 후보](../results/paired_candidate_shortlist.csv) · [부모 DB 후보](../results/parent_tddft_candidates.csv) · [원저 재계산](../results/publication_screening_recount.csv) · [불일치 기록](literature/corrections.md)

개발 표본만으로 수행한 탐색적 5-fold 그룹 교차검증에서 TD-DFT와 분자 구조를 쓴 RF 잔차 모델의 MAE는 0.279 eV였다. 같은 폴드에서 M2는 0.292 eV였다. 이 수치는 잠금 평가와 분리해 후속 가설을 설정하는 데 사용한다. [개발 교차검증](../results/development_rf_metrics.csv)

## 논의와 추가 수행 계획

선형 보정은 간격 오차를 줄였지만 평가 분자 2개에서 관찰한 복합 선별의 한계는 S₁과 f₁의 차이로 설명된다. 양성이 적으므로 혼합 선별의 결과는 이 잠금 세트의 관찰로 제한한다. 다른 기하와 기저를 사용한 계산값 간 차이를 실제 발광 오차로 해석하려면 상태 정의와 환경을 통제한 검증이 필요하다.

다음 연구에서는 ASIHOZ·QIHFAQ과 부모 선별 후보의 기하, 상태 추적과 전이 특성을 확인한다. 학습과 평가 조건을 유지한 채 구조 설명자와 분자 지문으로 물성별 비선형 잔차를 비교하고, 불확실성과 적용 범위를 추정한다. 후보 회수와 오차를 동시에 검증한 다음 다목적 Pareto 선별과 신규 구조 역설계로 확장한다. 우선순위 후보에는 같은 기하에서의 후속 계산, 발광·수명 측정, 소자 조건을 명시한 검증을 설계한다.

## 부록

- [문헌 목록과 범위](literature/literature_matrix.csv), [핵심 원문 근거](literature/core_reading_notes.md)
- [전공 공부 메모](../wiki/concepts/study_note_01.md), [AI 활용과 연구자 결정](../wiki/decisions/research_decisions.md)
- [원본과 버전](../data/data_manifest.json), [분할과 설정](../results/analysis_lock.json), [재현 방법](../README.md)
- [첫 실행 보고](first_run_report.md), [발표 설계](../presentation/OLED_PPT_design_v1.2.md)
