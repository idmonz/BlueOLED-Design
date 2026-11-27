# BlueOLED-Design 전자 상태 대응 감사

2026년 11월 27일 · 실행 ID `20261127-p25-01` · Phase 2 실행 `20261127-p2-01` 계승

## 확인한 현상

대각 SC-NEVPT2에서 두 단일항의 에너지 순서가 역전될 수 있다. 저자의 공개 추출 코드는 에너지를 다중도별로 정렬하지만 (f_1,f_2)는 고정 root 1과 2의 전이에서 읽는다. 공식 ORCA 로그에서 에너지 순위 1위에 root 2가 놓인 분자의 공개 (f_1)이 root 1에 대응하는 사례를 직접 확인했다. 이 문제는 에너지 순위에 맞춰 (S_1)과 (f_1)을 사용하는 계산 선별을 바꾼다. [저자의 영구 버전 코드](https://github.com/OrganicAI-Lab/PSDI_Benchmark_Set_1500/blob/fb0ece43a3420306250f60330b0accab21cecc84/4_cclib.py#L46-L53) · [PSDI 열 정의](https://data-collections.psdi.ac.uk/records/hp1kg-21m81/preview/README.md?include_deleted=0)

## 1. 전체 1,581개 진단

Zenodo 및 PSDI 공개 CSV에서 ID와 InChI를 연결하고 SA-CASSCF와 SC-NEVPT2의 12개 수치 열을 대조했다. 원본 (f>10^{-5}), 허용 오차 0.01 eV, 에너지 분리 (>0.02) eV 조건으로 독립 재계산한 결과 첨부 감사의 모든 표 열이 일치했다. [Zenodo](https://zenodo.org/records/19548907) · [PSDI v3](https://data-collections.psdi.ac.uk/api/records/ffxg4-z2e65) · [재계산 표](state_alignment_diagnostic.csv) · [첨부와 비교](diagnostic_reconciliation.json)

| 기본 간접 진단 | 분자 수 |
|---|---:|
| 직접 대응만 일치 | 1,056 |
| 명확한 교차 대응 신호 | 311 |
| 두 대응 모두 허용 | 20 |
| 두 대응 모두 불일치 | 15 |
| 근접 에너지 교차 신호 | 5 |
| 작은 (f) 등으로 제외 | 174 |

같은 root의 전이 쌍극자 행을 재사용했다면 (f=(2/3)E_mathrm{Ha}|mu|^2)에서 (E_mathrm{SC}=E_mathrm{SA}f_mathrm{SC}/f_mathrm{SA})가 성립한다. 허용 오차를 0.002/0.005/0.010/0.020/0.050 eV로 바꾸면 기본 (f) 하한과 분리 기준에서 명확한 교차 신호는 각각 301/309/311/315/298개였다. 근접한 두 상태는 허용 오차가 커지면 두 배정이 모두 가능하다. 에너지 0.001 eV와 (f) 9자리의 고정 정밀도를 가정한 역산 구간에서 157개가 양쪽 불일치였다. 일부 과학 표기법 수치의 끝자리 정밀도를 적용하면 밝기 때문에 제외된 45개를 제외하고 양쪽 불일치는 0개, 명확한 교차 신호 345개와 근접 신호 14개였다. 이 구간 진단은 실제 표기 관측에 근거한 보조 가설이다. [민감도 표](state_alignment_sensitivity.csv)

같은 절대 반올림 폭도 (f)가 작을수록 비율의 상대 오차를 키운다. (f_mathrm{SA}=0)에서는 비율이 정의되지 않는다. 이 경우에도 원래 로그의 root ID와 에너지·전이는 직접 대조할 수 있다.

BOPFUI의 두 (S_1) (f)가 공개 CSV에서 모두 `1.30E-05`인 데 비해 ORCA는 0.000012989와 0.000013043을 인쇄했다. 두 값은 공개 표기의 반올림 구간에 들어가고 직접 대응을 지지했다. SSOXAM02는 공개 (f_2=0)이어서 비율 진단 대상에서 제외됐으며, ORCA에서 확인한 두 root는 공개 순위와 일치했다. 라벨 순위 교정과 약한 전이의 표시 정밀도 차이는 별도 표에 기록했다. [표기 차이](published_f_rounding_evidence.csv) · [검증 표본](state_alignment_verified.csv)

## 2. 공식 ORCA 로그에서 동일 root 확인

공식 PSDI 전자구조 레코드의 크기와 제공 MD5, 로컬 SHA-256을 기록했다. 로그의 정상 종료와 CAS-SCF 에너지 또는 기울기 수렴을 확인했다. SA-CASSCF, 대각 SC-NEVPT2, QD-NEVPT2에서 다중도와 ORCA root 번호로 에너지와 전이를 연결했다. 에너지 순위, 벡터와 제곱, 전이 세기, 로그 줄 번호를 보존했다. 대각 NEVPT2 스펙트럼은 같은 root의 SA-CASSCF 쌍극자와 보정 에너지를 사용했다. 별도 QD 계산에는 수정 파동함수의 CI 가중치가 있으며, QD root 번호는 대각 root와 독립적으로 읽어야 한다. [수집 및 검증 기록](quantum_log_evidence_manifest.json) · [에너지·전이 대응](state_root_mapping.csv) · [QD 구성](qd_dominant_configurations.csv)

우선순위 목록 13개와 진단 유형·화학 구조의 대표 표본 6개를 합한 **19개 공식 로그**를 직접 검증했다. 로그 크기의 합은 1,094,448,033바이트다. 13개 분자에서 대각 순위와 공개 전이 세기의 root가 달랐고, 6개는 순위가 일치했다. 참조 수정표는 두 단일항에 대해 26개 필드의 원본·수정값을 기록한다. 이 표본은 후보 판정 변화와 대표 사례를 우선했으므로 13/19는 전체 데이터의 발생률 추정치로 쓰지 않는다. [검증된 19개](state_alignment_verified.csv) · [수정표](reference_label_corrections.csv)

| 분자 | 대각 (S_1) (eV) | 같은 상태의 root | 공개 (f_1) | 로그 확인 (f_1) | 판정 |
|---|---:|---:|---:|---:|---|
| ASIHOZ | 2.973 | 1 | 0.065099099 | 0.065099099 | 통과 유지 |
| QIHFAQ | 3.185 | 1 | 0.074711208 | 0.074711208 | 통과 유지 |
| SAJQUP | 3.108 | 2 | 0.134889955 | 0.474124522 | 통과 유지 |
| GATFUE | 2.881 | 2 | 0.051789591 | 0.001795316 | 탈락으로 변경 |
| ZOWJUQ | 2.700 | 2 | 0.057718246 | 0.003303263 | 탈락으로 변경 |
| ATUSAL | 3.117 | 2 | 0.021510751 | 0.693782231 | 통과로 변경 |
| FEVXOW | 2.807 | 2 | 0.019901938 | 0.057431707 | 통과로 변경 |
| WOKPIX | 2.733 | 2 | 0.012764790 | 0.057841675 | 통과로 변경 |
| QIBKER | 2.716 | 2 | 0.012313863 | 0.073378726 | 통과로 변경 |

SAJQUP의 대각 로그는 105389행에서 root 2 전이를 3.108462 eV와 (f=0.474124522)로 출력한다. 공개 (f_1=0.134889955)는 105390행의 root 1 전이로, 같은 스펙트럼에서 3.406249 eV에 해당한다. GATFUE와 ZOWJUQ도 root 2가 최저 단일항이며, 적용한 (f_1) 하한 0.05를 넘는지 여부가 바뀐다. [SAJQUP](https://data-collections.psdi.ac.uk/records/wmk2g-ek742) · [GATFUE](https://data-collections.psdi.ac.uk/records/5x1ze-xs780) · [ZOWJUQ](https://data-collections.psdi.ac.uk/records/z4622-g9y03) · [로그 줄과 수정 근거](reference_label_corrections.csv)

QIBKER는 0.017 eV로 근접한 두 단일항을 갖는다. 기본 가상 교환은 명확한 교차 신호 311개에 적용되어 이 분자는 포함되지 않았다. 대각 로그에서는 root 2가 가장 낮고 (Delta E_{ST}=0.072) eV이며, 그 root의 (f=0.073378726)을 적용하면 통과한다. 별도 QD-NEVPT2 스펙트럼의 최저 단일항 에너지는 2.678 eV로 선별 창 아래다. 후보 추가는 상태를 정렬한 대각 참조의 결과이며, 프로토콜에 따라서도 판정이 달라진다. [QIBKER 공식 로그](https://data-collections.psdi.ac.uk/records/t9g3q-awv64) · [개별 후보 변화](candidate_membership_changes.csv)

간접 교차 신호를 낸 기본 진단 316개의 공식 개별 레코드를 모두 찾았다. 공개 파일 크기의 합은 19,981,498,863바이트다. 이 가운데 303개는 로그 직접 검증을 기다린다. 전체 미검증 1,562개는 공개 상태를 유지했다. 이 목록의 메타데이터와 실제 획득한 로그는 상태를 나눠 기록했다. [316개 코드와 레코드](psdi_cross_log_catalog.csv) · [미해결 라벨](unresolved_state_labels.csv)

## 3. 참조판과 후보 민감도

공개판과 로그 검증 공통 표본, 미해결 교차 의심판, 미확인판을 관리한다. 보정 반영판은 정상 로그에서 상태 순위와 root가 달랐던 행에만 전이 세기를 순위별로 연결했다. 표시 정밀도가 낮은 값의 차이는 별도 기록했다. 수정하지 않은 행은 공개값을 계속 사용하므로 보정 반영판의 전체 후보 수에는 미검증 행이 포함된다. 모든 판의 에너지와 선별 경계는 이전에 고정한 정의를 유지한다. [참조 매니페스트](reference_dataset_manifest.json) · [간접 교차 의심](suspected_alignment_mismatch.csv) · [선별 변화](candidate_membership_changes.csv)

공개 참조에서는 23개 후보가 있었고 TD-DFT (f_1)에서 그중 22개가 탈락했다. 명확한 교차 신호 311개 모두에서 (f_1,f_2)를 맞바꾸는 가상 실험은 2개 탈락과 3개 추가로 24개를 만들었다. 원본 로그로 확인한 변경에는 QIBKER가 추가되어 **공개 23개 중 2개 탈락, 4개 추가, 현재 보정 반영판 25개**가 됐다. 검증 공통 표본 19개 안에서는 6개에서 8개로 변했다. 보정 반영판의 25개 가운데 TD-DFT (f_1)에서 24개가 탈락했다. 다른 물성을 고정하고 간격만 대입했을 때 회수는 공개판 0/23, 보정 반영판 0/25였다. 간격과 (f_1)을 함께 대입했을 때는 9/23과 11/25였다. [후보 민감도](phase2_candidate_sensitivity.csv) · [개별 후보 변경](candidate_membership_changes.csv)

Phase 2의 저장된 개발 1,223개 예측과 고정 분할을 사용해 같은 ID의 공개 및 보정 라벨을 대조했다. 공개 전수 비교, 검증 공통 표본, 미해결 교차 신호 제외 표본의 분모를 각각 명시했다. 화학 범주별 분모·골격 그룹·공개 (f_1) 중앙값을 함께 제공한다. 로그 회수는 후보 변경 분자를 우선한 층화 사례 조사여서, 검증된 집단에서 지표가 달라져도 원래 표본에 일반화할 수 없다. 다른 물성을 고정한 조건부 참조 대입 실험 두 버전을 재계산했다. [고정 예측 민감도](phase2_fixed_prediction_sensitivity.csv) · [화학 조성](phase2_cohort_composition.csv) · [조건부 참조 대입](phase2_reference_replacement.csv)

| 동일한 기존 직접 간격 OLS 예측 | 공개판 회수 | 보정 반영판 회수 | 공개판 → 보정 반영판 거짓 양성 |
|---|---:|---:|---:|
| 개발 전수 1,223개 | 9/21 | 8/23 | 93 → 94 |
| 로그로 확인한 개발 공통 13개 | 3/4 | 2/6 | 1 → 2 |
| 미확인 기본 교차 신호 제외 986개 | 9/21 | 8/23 | 82 → 83 |

## 4. Phase 3의 실행 범위

Phase 3A에 사용할 수 있는 직접 확인 자료는 개발 1,223개 중 13개이며 보정판 양성은 6개다. 기존 개발 폴드 중 하나에는 확인된 양성이 없다. 검증 사례는 후보가 바뀔 가능성을 기준으로 많이 선정했다. 이 표본으로는 (C,G) 공동 예측과 (f_1) 직접 회귀 및 동일 상태 (|mu|^2) 보정의 성능을 비교하기 어렵다. 현재는 Phase 2의 고정 예측으로 후보 거리, 골격 다양성 우선, 원본 TD-DFT, 무작위 100회, 구간 겹침·적용 범위 점수의 예산별 비교를 실제로 수행했다. (K=10,25,50,100)에서 선택 수, FP, Precision@K, Recall@K, enrichment factor와 선택 그룹을 계산했다. 보정 반영판의 전체 개발 상위 50개에서 원본 TD-DFT 거리 순위는 7개, OLS 거리 순위는 4개, 다양성 우선 RF는 4개, 무작위는 평균 1.07개를 회수했다. 구간 점수는 개별 물성의 구간 겹침을 쓰며 결합 확률 추정은 후속 검증 항목이다. 각 외부 폴드와 전체 풀을 따로 평가했고, 풀의 서로 다른 점수 척도는 분위수 표에 보고했다. [Phase 3 진행 조건](phase3_gate.json) · [예산별 순위](candidate_budget_fixed_rankings.csv) · [폴드별 척도](candidate_rank_score_scales.csv)

참조군이 넓어지면 동일한 내부 골격 분할에서 원본 TD-DFT, 평균 잔차, OLS, RF·ExtraTrees·CatBoost 잔차 모델과 공동 예측 모델을 비교한다. (S_1=C+G/2)와 (T_1=C-G/2)로 복원해 간격을 일치시키고, 검증된 동일 상태의 (f)와 (E)에서 (|mu|^2) 표적을 구축한다. 결합 후보 점수 모델의 선택과 보정에는 외부 폴드의 라벨을 사용하지 않는다. 최초 358개는 이미 관찰된 평가로 보존한다.

독립 신규 참조군에는 기존 1,581개와 refcode·연결성이 겹치는 구조를 제거한 45,746개 Liverpool 분자에서 무작위 5개, TD-DFT 우선 5개, 신규 골격 5개를 사전 등록했다. AI 우선, 불확실성 우선, 청색 TADF 문헌 구조군에 각 5개 슬롯을 예약했다. 새 참조값과 두 핵심 사례의 교차 계산은 로컬 명령 경로에서 적합한 엔진이 확인되지 않아 BLOCKED다. 현재 단계에서 한 후보당 추가 참조 계산 한 건으로 비용을 비교하며 실제 실행 시간은 미측정이다. [외부 참조 후보](external_reference_queue.csv) · [등록 정책](external_reference_protocol.json) · [기하 교차 입력](../../phase2/20261127-p2-01/quantum_inputs/README.md)

## 5. 보존 및 제출

원저의 모집 규칙 >0.250 대 >0.350은 실행한 코드와 난수 시드 확보 이후에야 해결할 수 있다. 상태 순위와 추출 규칙을 함께 질의하는 영문 초안을 저장했다. 교수의 강의 DB 인정도 미확인이다. 12월 10일 제출 초고는 이번 로그 검증과 선별 민감도를 반영했다. 기존 Term Paper v2 및 PPT 설계 v1.3, Phase 1·2의 데이터와 증거를 SHA-256으로 확인했다. 새 매니페스트는 상대 경로를 POSIX 구분자로 기록하고 이전 Windows 표기를 읽을 수 있게 했다. [저자 문의 초안](author_inquiry_draft.md) · [Term Paper v3](term_paper_draft_v3.md) · [PPT 설계 v1.4](OLED_PPT_design_v1.4.md) · [보존 검증](prior_integrity.json)

| 실행 항목 | 상태 | 범위 |
|---|---|---|
| 2.5A 전체 자료 재계산 | PASS | 1,581개 공개 수치, 표시·허용 오차의 민감도, 독립 감사 대조 |
| 2.5B 직접 검증 | PASS | 우선 목록과 대표 사례의 원본 ORCA 상태 대응. 추가 의심군은 아래 매니페스트에 미확인으로 기록 |
| 2.5C 참조 버전과 후보 목록 | PASS | 원본 보존, 검증된 변경과 미확인 표본 분리 |
| 2.5D 기존 예측 재평가 | PASS | 개발 자료의 고정 예측을 같은 ID의 라벨별로 비교 |
| 3A 공동 예측 신규 학습 | BLOCKED | 로그 확인 표본 수와 선택 특성으로 학습·검증 조건 미충족 |
| 3B 탐색 목적 비교 | PARTIAL | 기존 예측의 예산별 회수·다양성 비교를 실행. 새 모델에 대한 목표 최적화는 후속 |
| 3C 독립 참조 계산 | BLOCKED | 초기 독립 후보 사전 등록 완료. 계산 엔진과 자격 확인 대기 |

프로젝트 루트에서 `.venv/Scripts/python.exe`로 `blueoled.state_alignment.diagnostic`, `acquire_logs`, `inventory`, `log_audit`, `reevaluate`, `external_queue`, `verify_run`을 실행한다. 진단 모듈에 두 독립 감사 파일의 경로를 명시하며, Tier 5는 `acquire_logs --extra IPUMUC QIBKER BOPFUI PELJOG FAXYUZ SSOXAM02`로 실행했다. [검증 로그](validation.log) · [실행 해시](run_provenance.json)
