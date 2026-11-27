# 청색 TADF 후보 선별에서 물성 보정과 후보 회수가 갈리는 이유

BlueOLED-Design Term Paper 초고 v2 · 2026년 11월 27일 · 제출 기한 2026년 12월 10일

## 초록

청색 열활성화 지연형광(TADF) 소재의 계산 선별에서 TD-DFT와 SC-NEVPT2 결과가 엇갈리는 원인을 조사했다. Zenodo, Liverpool, PSDI에서 확인한 공통 1,581개 분자는 개발 1,223개와 최초 고정 평가 358개로 나뉜다. 최초 평가에서 선형 보정은 에너지 간격의 평균 절대 오차(MAE)를 0.386에서 0.282 eV로 낮췄고, S₁과 전이 세기까지 적용한 선별에서는 참조 양성 두 개를 모두 놓쳤다. 전체 참조 양성 23개 중 22개가 TD-DFT 전이 세기 조건에서 탈락했으며, 간격에 참조값을 대입해도 회수는 0개였다. 두 분자의 공개 전자구조 로그에서는 CSV의 SC-NEVPT2 전이 세기가 SA-CASSCF 전이 쌍극자와 보정 전이 에너지에서 산출됨을 확인했다. 개발 내부 평가에서 물성별 비선형 모델은 평균 오차를 줄였으나, MAE로 고른 모델은 21개 양성을 모두 놓쳤다. 계산 물성 예측과 후보 회수는 별도로 검증해야 한다.

## 1. 서론

작은 단일항–삼중항 간격 ΔEₛₜ는 열적 역계간전이의 설계 지표다. 수직 S₁ 에너지와 oscillator strength f₁은 각각 발광 색과 광학 전이를 고려하기 위한 계산 선별 지표다. 실제 발광과 소자 수명은 상태의 전자적 성격, 진동·스핀 결합, 매질 및 소자 조건을 함께 다뤄야 한다. 청색 다중공명 TADF의 실험 원전과 계산 선별·Δ-learning 원전을 비교했다. 45편의 DOI와 핵심 10편의 읽기 범위를 문헌 자료에 기록했다. [TADF 메커니즘](https://www.nature.com/articles/ncomms13680) · [청색 MR-TADF 실험](https://pmc.ncbi.nlm.nih.gov/articles/PMC12501214/) · [다중참조 선별 원저](https://strathprints.strath.ac.uk/97072/) · [TADF Δ-learning](https://doi.org/10.1063/5.0263384) · [문헌 목록](../../research/literature/literature_matrix.csv)

## 2. 데이터와 방법

Liverpool 원본은 48,182행이고 연결성 및 유효 물성 기준을 적용한 부모 탐색 표본은 47,327개다. Zenodo v1과 PSDI v3의 짝 표본 1,581개를 Liverpool의 CSD refcode와 구조에 연결했다. 동일 분자의 반복 계산 행을 유지하고 부모 선별에서는 유효한 연결성 그룹에서 첫 CSD refcode를 대표로 사용했다. 짝 표본과 부모의 TD-DFT f₁ 중앙값은 0.0032와 0.0291이다. 강의 과제로서의 DB 인정은 교수 확인 대기 상태다. [부모 DB 원전](https://pmc.ncbi.nlm.nih.gov/articles/PMC8844419/) · [원본 출처와 무결성](../../data/data_manifest.json) · [교차 감사](../../results/data_audit.json) · [물성 분포](../../results/parent_vs_paired_distribution.csv)

Phase 1은 동일 연결성·Bemis–Murcko 골격과 비고리 Morgan/Tanimoto(≥0.80) 유사도 그룹을 고정했다. 최초 홀드아웃에서 M0는 원본 TD-DFT 간격, M1은 평균 잔차 가산, M2는 OLS 선형 보정이다. Phase 2에서는 기존 결과가 공개된 홀드아웃을 새 모델의 개발과 평가에서 제외했다. 같은 개발 1,223개에서 시드 42, 골격 그룹 외부 5-fold와 내부 3-fold를 사용했다. S₁, T₁, f₁, ΔEₛₜ 각각에 원본, 평균 잔차, OLS, RF, RF 잔차, ExtraTrees 잔차를 비교했다. 간격 직접 예측과 S₁−T₁ 유도 예측을 별도로 평가했다. 참조는 짝 데이터의 SC-NEVPT2 계산값이다. [최초 분할·모델 고정](../../results/analysis_lock.json) · [Phase 2 설정](model_phase2_settings.json) · [개발 분할](development_fold_manifest.csv)

후보의 조건은 0≤ΔEₛₜ≤0.20 eV, 수직 S₁ 2.7–3.2 eV 및 f₁≥0.05다. 음의 ΔEₛₜ를 회귀와 별도 INVEST 탐색에서 보존했다. f₁ 예측의 하한은 0이고 상한은 설정하지 않았다. 검색 기준과 구별되는 원저의 부모 모집 기준은 Decimal로 재계산해 임계값, 교집합과 무작위 표본 가정을 점검했다. [계산 후보 정의](../../results/analysis_lock.json) · [원저 규칙 감사](selection_rule_provenance.md)

## 3. 결과

### 3.1 원저 모집 규칙의 출처

원저 §2.1의 f₂−5f₁ 경계는 >0.250이며 PSDI 공개 버전 세 개의 설명은 모두 >0.350이다. 원래 Liverpool 행의 A∪B는 3,057개와 2,775개, 짝 표본의 A∪B는 1,396개와 1,256개다. 짝 표본에서 두 조건 밖은 185개와 325개다. 데이터 스냅샷과 모집 규칙이 동일하다는 전제에서 185개는 원저가 보고한 무작위 표본 186개와 일부 중첩해 양립할 수 있다. 실제 선택 코드와 시드, 중간 목록 및 계산 수렴 제외 명단을 확보하지 못해 최초 실행 임계값은 미확인이다. [출판본](https://strathprints.strath.ac.uk/97072/) · [PSDI 버전](https://data-collections.psdi.ac.uk/api/records/ffxg4-z2e65/versions) · [재계산](selection_threshold_recount.csv)

### 3.2 최초 평가와 23개 후보의 탈락

| 최초 358개 평가 | 간격 MAE (eV) | RMSE (eV) | 편향 (eV) | 간격 기준 Recall | 세 물성 회수 |
|---|---:|---:|---:|---:|---:|
| M0 | 0.386 | 0.509 | +0.167 | 30.6% | 0/2 |
| M1 | 0.344 | 0.485 | −0.058 | 54.1% | 0/2 |
| M2 | 0.282 | 0.414 | −0.038 | 40.5% | 0/2 |

전체 짝 표본에서 SC-NEVPT2만 통과한 23개 중 TD-DFT 기준 탈락은 f₁에서 22개, ΔEₛₜ에서 16개, S₁에서 14개였다. 가장 많은 조합은 세 조건 동시 실패 8개와 간격·f₁ 실패 7개였다. 다른 TD-DFT 값을 고정하고 간격의 참조값만 대입했을 때 회수는 0/23, f₁만 대입했을 때 2/23, 두 물성을 함께 대입했을 때 9/23이었다. S₁과 f₁을 함께 대입하면 7/23이 회수됐다. 이 실험은 지정한 물성만 완전히 교체하는 진단이다. 부모 DB에서 선별한 GITWEO·MUKJOR·VUYYIA는 계산 우선 검토 대상으로 남겼다. [최초 지표](../../results/model_metrics.csv) · [최초 회수](../../results/candidate_recovery.csv) · [23개 분류](candidate_failure_taxonomy.csv) · [완전 대입](candidate_oracle_ablation.csv) · [부모 후보](parent_candidate_cards.md)

### 3.3 ASIHOZ와 QIHFAQ의 공개 전자구조 증거

| 분자 | S₁ TD-DFT → SC-NEVPT2 (eV) | f₁ TD-DFT → SC-NEVPT2 | ΔEₛₜ TD-DFT → SC-NEVPT2 (eV) |
|---|---:|---:|---:|
| ASIHOZ | 3.2316 → 2.973 | 0.001100 → 0.065099 | 0.2689 → 0.169 |
| QIHFAQ | 3.5182 → 3.185 | 0.003500 → 0.074711 | 0.1709 → 0.048 |

두 refcode의 원래 Gaussian 로그와 최적화 XYZ 및 ORCA 출력으로 수치와 상태를 대조했다. 양쪽 사례의 S₁과 S₂에서 CSV의 대각 SC-NEVPT2 f는 SA-CASSCF 전이 쌍극자에 보정된 에너지를 적용한 결과와 일치했다. 별도 QD-NEVPT2 스펙트럼도 확인했다. 두 기하의 대응 중원자 RMSD는 0.331 Å와 0.293 Å다. 다중참조 triplet root 순서, CI 구성, 활성공간 점유 자료를 추출했다. TD-DFT와 다중참조 결과의 차이를 기하, 기저, 전자구조 및 상태 대응으로 분해할 수 있는 새 교차 계산과 NTO는 미수행이다. 이 두 구조의 실험 TADF와 소자 성능은 미확인이다. [두 사례의 구조와 전자 상태](ASIHOZ_case_study.md) · [QIHFAQ](QIHFAQ_case_study.md) · [전이 쌍극자 감사](candidate_oscillator_provenance.csv)

### 3.4 개발 표본의 물성별 학습과 선별

| 개발 OOF 모델 | S₁ MAE (eV) | T₁ MAE (eV) | f₁ MAE | 직접 ΔEₛₜ MAE (eV) | 직접 간격 후보 회수 |
|---|---:|---:|---:|---:|---:|
| 원본 TD-DFT | 0.474 | 0.494 | 0.218 | 0.405 | 0/21 |
| RF 잔차, descriptor+TD-DFT | 0.377 | 0.262 | 0.176 | 0.272 | 0/21 |
| 내부 MAE 선택 | 0.386 | 0.269 | 0.190 | 0.280 | 0/21 |

독립 물성 OLS의 직접 간격은 9/21을 회수했고 93개 거짓 양성이 발생했다. Precision은 8.8%, Recall은 42.9%(95% 그룹 부트스트랩 23.5–66.7%)였다. OLS의 유도 간격에서는 회수가 0/21이었다. f₁ 경계 0.05 주변에서 비선형 모델로 개선된 f₁ 판정은 결합 선별의 회수 개선으로 이어지지 않았다. 참조 Pareto 앞면 10개와 어떤 예측 앞면의 중복도 1개 이하였고, 별도 보정한 명목 90% 간격의 개발 그룹 커버리지는 물성별 88.9–91.4%였다. [회귀 지표](property_metrics.csv) · [회수 및 상위 K](model_candidate_recovery.csv) · [물리 일관성](physical_consistency.csv) · [Pareto](pareto_metrics.csv) · [구간](uncertainty_coverage.csv)

## 4. 토의와 결론

두 방법의 간격을 보정해도 밝기와 수직 S₁이 함께 잘못 분류되면 양성은 회수되지 않는다. 공개 전자구조 로그로 확인한 SC-NEVPT2 f의 의미를 명시해 물성의 참조 정의를 일관되게 유지해야 한다. 양성이 21개인 내부 개발 결과는 순위나 회수 개선의 신규 일반화 검증을 위해 별도 참조군이 필요함을 보여준다. 제출 이후 동일 기하·기저 교차 계산 및 상태 대응을 우선한다. 추가 참조값으로 물리적으로 일관된 후보 순위와 불확실성을 검증한 뒤 다목적 최적화와 구조 역설계를 확장한다. [교차 계산 입력](quantum_inputs/README.md) · [Phase 2 연구 보고](phase2_research_report.md)

## 부록

- [문헌 45편과 읽기 범위](../../research/literature/literature_matrix.csv), [핵심 원문 근거](../../research/literature/core_reading_notes.md)
- [전공 공부 메모](../../wiki/concepts/study_note_01.md), [AI 활용과 연구자 결정](../../wiki/decisions/research_decisions.md)
- [수행 게이트와 재현 방법](phase2_status.md), [발표 설계 v1.3](OLED_PPT_design_v1.3.md), [초고 v1](../../research/term_paper_draft.md)
