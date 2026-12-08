# 청색 TADF OLED 발광체의 AI 기반 탐색을 위한 전자 상태 대응 검증 및 다중 충실도 물성 예측

Electronic-State Alignment Validation and Multi-Fidelity Property Prediction for AI-Driven Screening of Blue TADF OLED Emitters

AI 첨단 신소재 설계 입문 · 개인 Term Paper

<!-- private-cover -->

## 초록

청색 열활성화 지연 형광(TADF) 발광체를 탐색할 때 분자 에너지의 예측 오차가 작아지면 제한된 계산 예산에서 주목할 후보를 더 많이 찾을 수 있는지 조사하였다. Liverpool 부모 데이터에서 유효 선별 대표 47,327개를 구분하고, TD-DFT와 대각 SC-NEVPT2 계산이 함께 있는 1,581개를 연결하였다. 기존 골격 평가 358개에서 ΔEₛₜ 평균절대오차는 선형 보정으로 0.386에서 0.282 eV로 줄었으나, 세 물성의 계산 참조 양성 두 개를 모두 놓쳤다. 공개 참조 양성 23개 중 22개는 원본 TD-DFT 진동자 세기 조건을 충족하지 않았다. 공식 ORCA 로그 142개에서 에너지와 전이 세기를 상태 식별자로 연결하고, 고정 에너지 창 안의 123개를 모두 확인해 계산 후보 25개를 확정하였다. 개발 표본 1,223개의 중첩 그룹 검증에서 공동 에너지 모형의 ΔEₛₜ 오차는 0.405에서 0.277 eV로 줄었다. 같은 개발 표본의 상위 50개 통제 비교에서는 원본 조합 7개, 에너지 교체 4개, 진동자 세기 교체 2개, 두 물성군 교체 2개가 회수되었다. 이 결과로 참조 라벨의 상태 대응, 물성별 오차, 예산 내 후보 회수를 각각 검증하는 연구 방향을 채택하였다.

**핵심어**  청색 OLED, TADF, 전이 진동자 세기, 전자 상태 대응, 다중 충실도, 후보 회수

## 1. 서론

### 1.1 연구 배경

청색 OLED의 발광체는 높은 에너지의 빛을 내면서 전기적으로 생성된 엑시톤을 효율적으로 이용해야 한다. 유기 분자의 TADF는 삼중항의 일부가 열을 받아 단일항으로 돌아가 형광에 기여하는 경로를 제공한다. 좁은 단일항–삼중항 에너지 간격을 얻기 위해 전자와 정공의 공간 중첩을 줄이면 광학 전이가 약해질 수 있다. (1–4)

### 1.2 기존 소재와 데이터의 한계

연구자는 OLED 및 반도체 소재의 넓은 범위에서 청색 TADF와 실제 모델 구축을 선택하였다(D01). 소자 수명과 외부양자효율(EQE)을 직접 예측하는 방법도 고려했으나, 비교에 필요한 호스트, 도핑, 구조, 구동 조건과 열화 자료가 같은 규칙으로 연결되지 않았다. 공개 분자 구조와 계산 물성을 이용하면 기준과 평가 분모를 고정할 수 있었다.

### 1.3 연구 목적

연구 질문을 “같은 분자에서 계산 프로토콜 간 편차를 보정하면, 제한된 예산으로 세 조건의 계산 후보를 더 많이 찾을 수 있는가?”로 좁혔다. 현 단계의 직접 산출물은 계산 후보와 그 판정 근거다.

## 2. 선행 연구

### 2.1 연구주제와 키워드

청색 TADF, MR-TADF, TD-DFT, NEVPT2, Δ-learning, 골격 분할, 발광 분자 선별을 검색과 분류의 중심어로 사용하였다.

### 2.2 논문 수집 기준

문헌은 OLED·TADF와 MR-TADF, 들뜬상태 계산, 다중 충실도 및 Δ-learning, 구조 분할과 후보 검증의 다섯 갈래에서 모았다. DOI가 고유한 45편을 보존했다. 작업 기록은 선택한 원문 구간 확인 10편, 초록 확인 가능 22편, 서지 확인 13편으로 구분된다. 핵심 원문에서 읽은 절과 보충자료 확인 상태는 근거표에 남겼다. 이는 AI 지원 문헌 작업의 범위이며 학생의 독립 읽기 이력을 별도로 확인하지 못했다. [문헌 근거표](literature_evidence_matrix.csv) · [핵심 원문 검토 기록](../research/literature/core_reading_notes.md)

### 2.3 선행 연구와 물성의 전공 배경

TADF의 실험적 경로와 스핀–진동 결합 근거가 작은 간격 하나를 목표로 삼는 접근을 수정하게 했다. 초기 MR-TADF와 후속 청색 발광 실험은 구조 설계가 가능함을 보여 준다. PMMA 도핑막의 광발광과 소자 결과는 측정 조건이 다른 별개의 근거로 다뤘다. (1–4) 부모 DB와 다중참조 DB는 계산 조건과 표본 형성 과정이 다르다. (5, 6) 이미 TADF에서 잔차 학습과 물리 설명자 학습이 보고됐으므로, 이 연구의 초점은 알고리즘을 처음 제안하는 데 있지 않고 동일 분자의 참조 라벨과 후보 순위까지 검증하는 데 있다. (7–9) 문헌 자동추출 DB와 설계 분자의 실험 검증은 다음 단계의 외부 근거를 제공한다. (10–12)

엑시톤은 전자와 정공이 결합한 여기 상태다. 스핀 결합에 따라 단일항과 삼중항을 구분한다. 일반적 TADF에서는 삼중항에서 단일항으로 역계간전이(RISC)가 일어난 뒤 단일항에서 바닥상태로 방사 전이한다. ΔEₛₜ = E(S₁) − E(T₁)이 작으면 열적 장벽을 낮추는 데 유리할 수 있다. 실제 RISC에는 스핀–궤도 결합과 진동 결합, 국소 여기(LE)와 전하이동(CT) 상태의 배치도 관여한다. 교환 상호작용은 전자와 정공의 중첩에 의존하며 간격에 영향을 준다. 다중공명(MR) 설계에서는 인접 원자에 전자와 정공 성분을 다르게 배치해 작은 간격과 유의한 광학 전이를 함께 추구한다. (1–4)

원자단위계에서 길이 게이지의 전기쌍극자 진동자 세기는 **f = (2/3) E(Ha) |μ|²** 이다. E는 전이 에너지이고 μ는 전이 쌍극자이다. eV 값을 식에 넣으려면 27.2114로 나눠 하트리로 바꾼다. 세기 f₁은 해당 단일항 전이가 빛과 상호작용할 가능성의 지표다. PLQY, EQE, 수명에는 비방사 경로와 박막·소자 구조가 추가로 작용한다. 수직 S₁은 고정 기하의 계산 여기 에너지이며, 이완된 발광 파장과 별도로 해석한다.

| 탐색 물성 | 고정 조건 | 탐색에서의 역할 |
|---|---|---|
| ΔEₛₜ | 0–0.20 eV, 양 끝 포함 | 열적 역계간전이에 유리할 수 있는 구간 |
| 수직 S₁ | 2.7–3.2 eV, 양 끝 포함 | 청색 관련 여기 에너지 범위 지정 |
| f₁ | 0.05 이상 | 에너지 순위 1위 단일항의 전이 세기 확보 |

표 1. 프로젝트의 세 가지 계산 선별 기준. ΔEₛₜ의 부호는 분석 데이터에 보존하며 음의 간격은 일반 TADF 선별과 별도로 INVEST 가설로 보관한다.

## 3. 연구 방법

### 3.1 LLM 사용 방식과 의사결정

학생은 청색 TADF 주제와 실제 물성 모델·소재 탐색 범위를 선택하고 연구 실행을 승인하였다. 세부 대안과 근거는 AI 지원으로 기존 실험과 기록에서 정리되었으며, 연구자는 2026년 12월 8일 이를 연구 방향으로 채택하였다. 자료 선정, 단순 모형 비교, 참조값 대입, 원본 로그 판정, 대표성 부족에 따른 보류를 각 연구 단계에 기록했다. AI는 대안 제안, 코드와 데이터 감사, 문헌 정리와 원고·슬라이드 제작을 지원했다. 학생의 별도 독해나 계산 경험은 확인된 범위에서만 추가하여 제시한다. [결정 원기록](../wiki/decisions/research_decisions_20261204.md) · [D01–D11 요약](research_decision_summary.md)

### 3.2 소재 DB, 목표 물성과 자료 감사

Liverpool은 넓은 TD-DFT 탐색에 적합하나 같은 분자의 대각 SC-NEVPT2 목표가 전체에 있지 않다. 고충실도 표만 사용하면 프로토콜 간 보정을 평가하기 어렵다. 동일 CSD 식별자의 두 계산값을 짝지어 학습·평가하는 접근을 채택했다(D02). Zenodo v1과 PSDI v3의 공통 1,581개에서 구조와 공통 물성 12개를 확인했다. 부모 DB에는 48,182행과 구조 유효 연결성 47,484개가 있고, 세 물성에 유효한 대표 탐색 분모는 47,327개다. 동일 연결성의 반복 관측은 감사 표에 보존했다. (5, 6) [수집·라이선스 기록](../data/data_manifest.json) · [교차 감사](../results/data_audit.json)

| 범위 | 분모 | 분석 역할 |
|---|---:|---|
| Liverpool 원본 / 유효 선별 대표 | 48,182행 / 47,327개 | 부모 모집단과 탐색 |
| 교차 확인한 paired DB | 1,581개 | 프로토콜 비교와 전체 기술 분석 |
| 기존 골격 홀드아웃 | 358개 | Phase 1 사전 고정 평가 |
| 고정 개발 표본 | 1,223개 | 그룹 중첩 교차검증 및 통제 순위 평가 |
| P0 고정 에너지 조건 충족군 | 123개 | 후보 판정에 필요한 참조 상태 원본 전수 확인 |

표 2. 데이터와 평가 분모. 동일 연결성과 Bemis–Murcko 골격을 묶었고, 비고리 분자는 Morgan 지문의 Tanimoto 0.80 연결 성분을 사용했다. 분할 시드는 42로 유지했다. (7) [분할 명세](../results/split_manifest.csv)

모집 조건도 재현성에 영향을 준다(D05). 원저 방법과 PSDI 설명의 f₂ − 5f₁ 기준은 각각 >0.250과 >0.350으로 기록돼 있다. 두 조건의 합집합을 동일 계산으로 재현했을 때 Liverpool 원본은 3,057과 2,775행, paired 표는 1,396과 1,256행이었다. 이 결과는 기록 차이의 영향을 보여 주며 최초 실행의 필터와 난수 선택 기록은 확인이 필요하다. (6) [모집 기준 재계산](../phase2/20261127-p2-01/selection_threshold_recount.csv)

### 3.3 탐색 방법과 선형 기준선

초기에는 M0 원본 TD-DFT, M1 개발군 평균 잔차, M2 개발군 최소제곱(OLS) 보정을 먼저 비교했다(D03). 단순 보정은 훈련 표본에서의 프로토콜 차이와 구조 모델의 부가 효과를 분리할 기준을 준다. 평가 골격은 학습에 넣지 않았다. TD-DFT는 시간에 따른 전자밀도 응답으로 여기 에너지를 근사한다. CASSCF는 활성 궤도 내 여러 전자배치와 궤도를 함께 최적화하며, 대각 SC-NEVPT2는 각 참조 상태에 동적 상관 보정을 더한다. 기하·기저·방법이 함께 바뀌므로 SC-NEVPT2는 계산 참조로 사용했다. (5–9)

## 4. 결과

### 4.1 기본 보정과 다물성 회수 결과

| 모델 | ΔEₛₜ MAE (eV) | RMSE (eV) | 평균 편향 (eV) | 간격 기준 회수 | 세 물성 회수 |
|---|---:|---:|---:|---:|---:|
| M0 원본 | 0.386 | 0.509 | +0.167 | 34/111 | 0/2 |
| M1 평균 잔차 | 0.344 | 0.485 | −0.058 | 60/111 | 0/2 |
| M2 OLS | 0.282 | 0.414 | −0.038 | 45/111 | 0/2 |

표 3. 358개 기존 골격 홀드아웃의 기본 결과. 세 물성 평가는 S₁과 f₁을 원본 TD-DFT 값으로 고정했다. [고정 평가 기록](../research/term_paper_draft.md)

M2의 평균 오차가 가장 작았으나 간격 조건에서 M1이 더 많이 회수했고, 최종 목적함수에서 세 방법 모두 양성을 놓쳤다. 양성 두 개의 결과를 확대 해석하는 대신 1,581개 공개 참조에서 탈락 경로를 기술 분석했다(D04). 공개 참조 양성 23개 중 22개가 TD-DFT f₁ 조건을 벗어났다. 간격에 참조값을 완전히 대입해도 0/23, f₁만 완전히 대입하면 2/23, 간격과 f₁을 함께 대입하면 9/23이었다. 참조값 대입은 병목을 찾는 반사실 진단이며 실제 모델 성능과 분리된다. 연구자는 기준을 완화하거나 간격 모형만 더 복잡하게 만드는 대신 전이 세기와 라벨의 출처를 점검하는 방향을 채택했다. [Phase 2 분석](../phase2/20261127-p2-01/phase2_research_report.md) · [참조값 대입 결과](../phase2/20261127-p2-01/candidate_oracle_ablation.csv)

### 4.2 상태 대응 검증과 V4 계산 후보

Root는 계산에서 상태를 식별하는 번호이고 에너지 순위는 보정된 에너지를 정렬한 결과다. 대각 에너지 보정 후 두 root의 에너지 순서가 달라질 수 있다. 에너지를 정렬한 뒤 진동자 세기를 초기 root 순으로 붙이면 같은 행의 S₁과 f₁이 다른 상태를 나타낼 수 있다. 기존 추출 함수가 어떤 식별자를 쓰는지 고정 커밋으로 확인하였다. 같은 전이 쌍극자가 유지된다는 가정 아래 f의 비율로 대응 에너지를 역산해 311개의 뚜렷한 교차 신호를 얻었다. 오차 허용 폭과 작은 f의 영향 때문에 역산은 진단에만 사용했다(D06). [저자 추출 코드](https://github.com/OrganicAI-Lab/PSDI_Benchmark_Set_1500/blob/fb0ece43a3420306250f60330b0accab21cecc84/4_cclib.py) · [Phase 2.5 감사](../phase2_5/20261127-p25-01/state_alignment_audit_report.md)

표적 19개 로그를 원본에서 독립 재현하니 13개에서 대각 순위와 전이 세기의 root가 달랐다. 우선 선정된 표본의 비율은 전체 데이터의 오류율을 추정하지 못한다. QIBKER에서 근접한 두 상태의 에너지 차이는 0.017 eV였으며 단순 교환 규칙이 해당 사례를 놓쳤다. 공식 대각 로그에서 최저 단일항은 root 2이고 S₁은 2.716 eV, ΔEₛₜ는 0.072 eV였다. f₁은 공개 0.01231에서 실제 연결된 0.07338로 바뀌어 고정 기준을 통과했다. 별도 QD-NEVPT2의 2.678 eV는 해당 에너지 창 밖이다. QD는 근접한 참조 상태 사이의 상호작용을 유효 해밀토니안에서 다루므로 같은 root나 순위가 같은 파동함수를 뜻하지 않는다. [QIBKER 공식 상태 로그](https://data-collections.psdi.ac.uk/records/t9g3q-awv64)

전체 로그를 일괄 수집하거나 교차 신호만 자동 수정하는 방안 대신, 판정에 직접 영향을 주는 고정 에너지 창 P0를 먼저 전수 확인했다(D07). 파서는 블록·다중도·상태 및 전이 식별자로 에너지와 전이를 이어 붙인 뒤 순위를 정하고 원본 체크섬과 증거 줄을 기록한다. 공식 ORCA 142개가 파싱을 통과했으며 P0 123개 중 25개 적합, 98개 부적합이었다. V0의 23개에서 4개 추가, 2개 제외가 확인됐다. V4의 범위는 고정된 공개 3자리 에너지 창과 로그에서 대응을 확인한 전이 세기다. 전체 1,581개의 광학 참조를 확인하는 V5는 미완료다. [Phase 2.6 감사](../phase2_6/20261127-p26-01/state_alignment_audit_report_v2.md) · [V4 후보 카드](v4_candidate_cards.md)

![V4 후보 계산 전이 특성](assets/candidate_screen.png)

그림 1. V4 계산 후보 25개의 수직 S₁과 상태 대응 f₁. 청록 네 점은 V0에서 새로 들어온 후보이며 수평선은 f₁ 하한이다. 자료는 대각 SC-NEVPT2 에너지 및 로그 검증 f₁이다.

### 4.3 공동 에너지 모형과 통제 순위

S₁, T₁과 간격을 독립적으로 예측하면 각각의 값이 작게 틀려도 S₁ − T₁과 별도 간격 출력이 달라질 수 있다. 공동 에너지 중심 C = (S₁ + T₁)/2와 부호 있는 간격 G = S₁ − T₁을 학습하고 S₁ = C + G/2, T₁ = C − G/2로 복원했다(D08). 개발 1,223개에서 고정 외부 골격 5개 폴드와 내부 3개 그룹 폴드로 모형을 선택했으며, 원본 두 에너지와 RDKit 설명자를 입력으로 사용했다. 외부 폴드에 대한 예측으로 평가했고 358개 기존 홀드아웃을 새 검증으로 사용하지 않았다. [모형 설정](../phase2_6/20261127-p26-01/energy_model_settings.json)

| 개발 OOF ΔEₛₜ 모형 | MAE (eV) | RMSE (eV) |
|---|---:|---:|
| 원본 TD-DFT | 0.405 | 0.523 |
| 공동 OLS | 0.283 | 0.410 |
| 중첩 선택 공동 에너지 | 0.277 | 0.381 |

표 4. 개발 표본 1,223개의 중첩 골격 평가. 새 모형−공동 OLS의 MAE 차이는 −0.0061 eV이고, 고정 OOF 예측의 골격 짝 부트스트랩 95% 구간은 [−0.0183, +0.0042] eV다. 이 구간을 바탕으로 공동 OLS 대비 개선을 확정하기 어렵다. [오차와 불확실성](../phase2_6/20261127-p26-01/energy_model_paired_uncertainty.csv)

기존 K=50 비교는 에너지와 f₁이 동시에 바뀌었다. 새 분석에서는 같은 개발 예측과 V4의 개발 양성 23개를 고정하고 에너지 입력(S₁, G)과 f₁ 입력을 각각 교체했다. 순위 점수는 조건에서 벗어난 거리를 간격 0.20 eV, S₁ 창 폭 0.50 eV, f₁ 하한 0.05로 나눈 합이다. 작은 값부터 정렬하고 동점은 CSD refcode로 결정했다. A는 둘 다 원본, B는 새 에너지와 원본 f₁, C는 원본 에너지와 기존 OLS f₁, D는 새 에너지와 기존 OLS f₁이다. 기존 A·D의 회수·Precision·Recall·Enrichment를 재현했으며 새 적합이나 평가군 접근 없이 B·C를 계산했다.

| K | A 회수·정밀도·재현율·농축 | B 회수·정밀도·재현율·농축 | C 회수·정밀도·재현율·농축 | D 회수·정밀도·재현율·농축 |
|---|---|---|---|---|
| 10 | 2 · 20% · 8.7% · 10.63 | 3 · 30% · 13.0% · 15.95 | 1 · 10% · 4.3% · 5.32 | 0 · 0% · 0% · 0.00 |
| 25 | 4 · 16% · 17.4% · 8.51 | 3 · 12% · 13.0% · 6.38 | 1 · 4% · 4.3% · 2.13 | 1 · 4% · 4.3% · 2.13 |
| 50 | 7 · 14% · 30.4% · 7.44 | 4 · 8% · 17.4% · 4.25 | 2 · 4% · 8.7% · 2.13 | 2 · 4% · 8.7% · 2.13 |
| 100 | 8 · 8% · 34.8% · 4.25 | 7 · 7% · 30.4% · 3.72 | 7 · 7% · 30.4% · 3.72 | 6 · 6% · 26.1% · 3.19 |

표 5. V4 개발 양성 23개와 개발 전체 1,223개 기준 2×2 통제 비교. 정밀도는 회수/K, 재현율은 회수/23, 농축은 정밀도/(23/1,223)이다. [전체 자릿수와 FP·FN](controlled_property_ablation.csv)

![예산별 V4 회수](assets/controlled_recovery.png)

그림 2. 개발 OOF 예측을 고정한 네 조합의 예산별 V4 회수. K=50에서 에너지와 f₁을 각각 교체하면 회수가 모두 낮아졌고, K=10에서는 에너지 교체가 2개에서 3개로 늘었다.

원본의 순위가 모든 예산에서 최선이었던 것은 아니다. K=50에서는 원본 f₁을 유지할 때 에너지 교체 효과가 7→4개이고 OLS f₁ 조건에서는 2→2개다. 에너지를 원본으로 유지한 f₁ 교체는 7→2개다. 이 조합들의 성능에는 보정 오차가 임계값 주변에 어떻게 분포하는지와 동일 순위 점수의 배치가 함께 작용한다. 두 구성요인을 바꾼 결과는 이 표본과 이 순위에서의 진단이며 보편적인 변수 중요도로 일반화하기 어렵다.

### 4.4 기하 파일럿과 새 모델의 적용 범위

ASIHOZ와 QIHFAQ에서 결정 좌표와 최적화 좌표를 비교했다(D10). 같은 PySCF PBE/def2-SVP 조건에서 두 기하의 최저 단일항과 삼중항을 계산했다. ASIHOZ의 최저 S₁은 2.248→2.099 eV, QIHFAQ는 1.814→1.936 eV였다. ΔEₛₜ 변화는 각각 −0.034, +0.040 eV였다. 두 분자에서 기하 민감도가 다른 방향으로 나타났다. 좌표 네 가지의 원자 순서와 인쇄 정밀도까지 기존 Gaussian 또는 ORCA 원본과 대조했다. 같은 좌표에서 계산 프로토콜과 엔진이 함께 달라지는 비교이므로 차이를 단일 요소의 효과로 배정하기 어렵다. 원래 M06-2X 분자 들뜬상태 계산은 미완료이며 PBE 결과로 원래 참조를 교체하지 않았다. NTO나 파동함수 겹침을 계산하지 않아 상태 성격의 연속성은 열린 질문이다. [기하 비교](../phase2_6/20261127-p26-01/pyscf_geometry_comparison.csv) · [동일 좌표 비교](../phase2_6/20261127-p26-01/pyscf_cross_protocol_comparison.csv)

새 f₁ 모형 학습은 보류했다(D09). 개발 표본 1,223개 중 직접 검증된 f₁은 102개이고 f₁ 하한 근방은 12개다. 검증군의 에너지 창 통과 비율 88.24%는 개발 전체 7.36%보다 높다. 후보 우선 감사에는 효과적이지만 전체를 대표하는 교정 표본으로는 편향이 강하다. 후보 회수를 개선하려면 밝기 값의 회귀 오차뿐 아니라 상태별 라벨 범위, 임계값 주변의 예측 불확실성, 골격 외 도메인에서의 신뢰도를 함께 확인해야 한다. [학습 보류 근거](../phase2_6/20261127-p26-01/oscillator_model_gate.json)

## 5. 추가 수행 계획

제출에서는 검증된 결과를 중심으로 연구 질문을 닫고(D11), 후속에는 다음 검증 순서를 적용한다. 첫째, 에너지 창 밖과 f₁ 기준 근방을 포함한 층화 골격 표본을 새로 확보한다. 데이터 1차 확인에서 사람이 표본과 상태 대응을 점검한 뒤 직접 f₁ 학습과 전이 쌍극자 기반 학습을 비교한다. 둘째, 가용한 계산 예산을 명시해 후보 회수와 불확실성을 함께 평가한다. 셋째, 독립 계산에서 동일 기하·상태 추적을 사전 정의한다. 어느 방법이 순위를 바꾸는지 확인한 뒤 구조 생성과 Pareto 선별을 시작한다. 넷째, 확보 가능한 분자를 호스트 및 농도를 명시해 PL, 시간분해 발광, PLQY, 색좌표와 소자 평가로 연결한다. (10–12) [세부 후속 검증 계획](future_research_roadmap.md)

## 6. 결론

고정 골격 평가에서 간격 보정은 평균 오차를 줄였고, 제한 예산에서의 세 물성 후보 회수에는 그대로 이어지지 않았다. 실패 원인의 범위를 좁히려면 진동자 세기 예측과 그 참조값이 에너지 순위와 올바르게 연결되었는지 함께 검증해야 했다. 원본 로그 감사로 P0의 계산 후보 25개와 각각의 판정 근거를 확보했다. 그 참조판에서 실시한 에너지×진동자 세기 통제 비교는 개선된 물성 오차와 선별 성능을 서로 다른 기준으로 평가해야 함을 보여 주었다. 이후의 모델 선택과 소재 탐색은 계산 오차, 후보 회수, 독립 상태 추적 및 실제 발광 검증의 증거를 차례로 요구한다.

## 참고문헌

(1) Uoyama, H.; Goushi, K.; Shizu, K.; Nomura, H.; Adachi, C. Highly efficient organic light-emitting diodes from delayed fluorescence. *Nature* **2012**, *492* (7428), 234–238. [10.1038/nature11687](https://doi.org/10.1038/nature11687)

(2) Etherington, M. K.; Gibson, J.; Higginbotham, H. F.; Penfold, T. J.; Monkman, A. P. Revealing the spin–vibronic coupling mechanism of thermally activated delayed fluorescence. *Nat Commun* **2016**, *7* (1), 13680. [10.1038/ncomms13680](https://doi.org/10.1038/ncomms13680)

(3) Hatakeyama, T.; Shiren, K.; Nakajima, K.; Nomura, S.; Nakatsuka, S.; Kinoshita, K.; Ni, J.; Ono, Y.; Ikuta, T. Ultrapure Blue Thermally Activated Delayed Fluorescence Molecules: Efficient HOMO–LUMO Separation by the Multiple Resonance Effect. *Advanced Materials* **2016**, *28* (14), 2777–2781. [10.1002/adma.201505491](https://doi.org/10.1002/adma.201505491)

(4) Hao, J.; Ochi, J.; Tanaka, K.; Mamada, M.; Naveen, K. R.; Kondo, Y.; Kondo, M.; Hatakeyama, T. Late-stage direct double borylation of B/N-based multi-resonance framework enables high-performance ultra-narrowband deep-blue organic light-emitting diodes. *Nat Commun* **2025**, *16* (1), 8867. [10.1038/s41467-025-63908-y](https://doi.org/10.1038/s41467-025-63908-y)

(5) Omar, Ö. H.; Nematiaram, T.; Troisi, A.; Padula, D. Organic materials repurposing, a data set for theoretical predictions of new applications for existing compounds. *Sci Data* **2022**, *9* (1), 54. [10.1038/s41597-022-01142-7](https://doi.org/10.1038/s41597-022-01142-7)

(6) Zollner, M.; Nematiaram, T. A multireference excited state database for correlation-aware screening of organic semiconductors in excitonic energy-materials discovery. *J. Mater. Chem. A* **2026**, *14* (55), 37871–37886. [10.1039/d6ta04292a](https://doi.org/10.1039/d6ta04292a)

(7) Wu, Z.; Ramsundar, B.; Feinberg, E. N.; Gomes, J.; Geniesse, C.; Pappu, A. S.; Leswing, K.; Pande, V. MoleculeNet: a benchmark for molecular machine learning. *Chem. Sci.* **2018**, *9* (2), 513–530. [10.1039/c7sc02664a](https://doi.org/10.1039/c7sc02664a)

(8) R., N.; Mondal, A. Enhancing the prediction of TADF emitter properties using Δ-machine learning: A hybrid semi-empirical and deep tensor neural network approach. *The Journal of Chemical Physics* **2025**, *162* (14), 144103. [10.1063/5.0263384](https://doi.org/10.1063/5.0263384)

(9) Sanyam; Das, B.; Mondal, A. Physics-guided machine learning of excited-state properties for the design of high-performance TADF emitters. *J. Mater. Chem. A* **2025**, *13* (39), 33553–33570. [10.1039/d5ta03374h](https://doi.org/10.1039/d5ta03374h)

(10) Huang, D.; Cole, J. M. A database of thermally activated delayed fluorescent molecules auto-generated from scientific literature with ChemDataExtractor. *Sci. Data* **2024**, *11* (1), 80. [10.1038/s41597-023-02897-3](https://doi.org/10.1038/s41597-023-02897-3)

(11) Shi, W.; Li, Y.; Zhang, Z.; Tan, Z.; Yang, S. Synthesis and characterization of machine learning designed TADF molecules. *Heliyon* **2024**, *10* (23), e40750. [10.1016/j.heliyon.2024.e40750](https://doi.org/10.1016/j.heliyon.2024.e40750)

(12) Nigam, A.; Pollice, R.; Friederich, P.; Aspuru-Guzik, A. Artificial design of organic emitters via a genetic algorithm enhanced by a deep neural network. *Chem. Sci.* **2024**, *15* (7), 2618–2639. [10.1039/d3sc05306g](https://doi.org/10.1039/d3sc05306g)

## 부록. 증거와 재현

- [최종 감사](final_research_audit.md)는 각 수치의 분모와 원본 경로를 연결한다.
- [통제 비교 재현 코드](reproduce_submission_analysis.py), [분석 잠금](../results/analysis_lock.json)과 [Phase 2.6 실행 해시](../phase2_6/20261127-p26-01/run_provenance.json)를 보존했다.
- [문헌 근거표](literature_evidence_matrix.csv)는 보고서 인용 번호와 전체 45편의 조사 범위를 연결한다.
- [V4 후보 카드](v4_candidate_cards.md)는 구조, 원전 DOI, 계산 물성, 상태 근거와 실제 적용 전 확인 사항을 보여 준다.
