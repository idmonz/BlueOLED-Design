# BlueOLED-Design 상태 대응 감사와 에너지 모델

2026년 11월 27–28일 · 실행 `20261127-p26-01` · 제출 기한 2026년 12월 10일

**공개 에너지 조건 123개 중 123개를 직접 판정했다.** 이 중 25개는 후보, 98개는 부적합이다. 직접 검증한 변경을 공개 라벨 위에 반영한 V2 후보 수는 25개다. 개발 1,223개의 중첩 골격 평가에서 에너지 모델의 간격 MAE는 원본 0.405 eV에서 0.277 eV로 낮아졌다. V4 상위 50개에서 원본 거리 순위는 7개, 새 에너지와 고정 $f_1$ 거리 순위는 2개를 회수했다. [후보 상태](candidate_verification_status.csv) · [모델 지표](energy_model_metrics.csv)

## 1. 파서와 독립 재현

지정 커밋의 두 추출 함수를 기존 원본 19개에 직접 실행했다. 공개 에너지와 고정 root에서 읽은 $f$가 CSV 표시 정밀도에서 재현됐다. 새 스트리밍 파서는 SA-CASSCF, 대각 SC-NEVPT2, QD-NEVPT2와 Liverpool의 Gaussian TD-DFT 블록을 구분한다. ORCA의 에너지 행을 다중도·root와 초기 상태가 같은 전이 행에 연결한 뒤 상태 레코드 전체를 정렬했다. 원본 SHA-256, 상태 번호, root, 에너지 순위, 전이 ID, 쌍극자 벡터, 인쇄 줄을 보존했다. 기하·프로토콜 간 전자 상태 추적은 별도 문제다. [Zollner·Nematiaram 2026](https://strathprints.strath.ac.uk/97072/) · [저자 코드](https://github.com/OrganicAI-Lab/PSDI_Benchmark_Set_1500/blob/fb0ece43a3420306250f60330b0accab21cecc84/4_cclib.py) · [재실행 결과](pinned_author_replay.csv) · [상태 Parquet](state_resolved_transitions.parquet)

이전 19개에서 13개의 교차와 QIBKER의 후보 판정이 재현됐다. QIBKER의 대각 root 2 전이는 $f_1=0.073378726$이고, 0.017 eV 간격 때문에 기본 간접 교환에는 포함되지 않았다. 전이 세기·전이 에너지·쌍극자 제곱이 있는 단일항 행 867개 중 867개가 인쇄 정밀도를 반영한 전기쌍극자 관계를 충족했다. `STATE`와 `ROOT`가 다른 경우, 준축퇴, 0 및 작은 $f$, 전이 누락, 비정상 종료, 방법 혼재와 상대 경로를 단위 테스트했다. [QIBKER 원본](https://data-collections.psdi.ac.uk/records/t9g3q-awv64) · [19개 독립 비교](phase25_independent_reproduction.csv) · [전공 메모](study_note_state_identity.md)

## 2. 직접 검증 범위와 참조판

공개 Zenodo와 PSDI의 동일한 계산 에너지를 대조했고, 3자리 에너지 수치에서 $0\le S_1-T_1\le0.20$ eV와 $2.7\le S_1\le3.2$ eV를 유리수로 평가했다. 공개 에너지 조건을 충족한 123개와 과거 후보가 P0에 포함된다. 어느 전이 세기가 대응하는지에 따라 $f_1\ge0.05$ 판정이 달라지는 사례를 먼저 확보했다. 원본 142개 중 이전 증거 19개를 재사용했고, 새 원본 123개를 공식 MD5와 크기로 확인했다. 142개는 모든 대상 에너지와 전이 라벨을 직접 검증했다. 최저 단일항 전이를 상태 순위에 맞게 수정한 분자는 13개다. 이 건수는 표적 감사 범위에 한정된다. [P0 목록](candidate_energy_eligible_ids.csv) · [로그 매니페스트](quantum_log_acquisition_manifest.json)

| 판정 | 수 |
|---|---:|
| 로그 검증 후보 | 25 |
| 로그 검증 부적합 | 98 |
| 미검증 공개 후보 | 0 |
| 미검증이고 공개 $f_2$로 추가 가능 | 0 |
| 미검증이고 공개 $f_1,f_2$ 모두 0.05 미만 | 0 |

고정한 공개 에너지 조건에서 후보 **25개**를 V4에 확정했다. V0에서 V4로 갱신하면서 4개가 추가됐고 2개가 제외됐다. 확인한 후보는 ASIHOZ, ATUSAL, BAQBUS, BIXMIG, BUSFIE, DARTAS, DUXXID, FEVXOW, GATXEH, HICZEB, JEFKUB, KOLLEE, LOBSAY, NOFRUX, OKUTUK, QIBKER, QIHFAQ, QQQAWY01, REDLUI, SAJQUP, SODWOX10, TUWPOS, WOKPIX, YURQAF, ZOYQIN다. 에너지와 $f$의 검증 상태를 별도로 기록했다. V0는 공개 23개, V1은 가상 교환 24개, Phase 2.5 V2는 25개로 보존했다. 이 실행 V2는 25개이고, V3는 로그로 검증한 물성만 포함한다. V4 상태는 `AVAILABLE`이며 V5는 전수 감사 대기다. [참조판 매니페스트](reference_version_manifest.json) · [물성별 신뢰도](reference_label_confidence.csv) · [후보 변동](candidate_membership_changes.csv) · [V4 후보](candidate_verified_v4.csv)

P1의 간접 정상군 10개를 $f_1$ 하한 기준 두 층에서 무작위 추출했다. 시드와 층별 모집단·선정확률을 다운로드 전에 기록했다. 표본에서 로그 10개를 확보해 $f_1$ 10개를 직접 확인했고 그중 0개는 상태 순위에 맞게 값을 변경했다. P1과 P2의 우선순위는 모집단 표에 보존했다. [층화 사전 추출](stratified_random_registration.csv) · [층화 검증](stratified_random_validation.csv) · [우선순위 모집단](audit_population.csv)

## 3. 에너지 모델과 후보 예산

기존 개발 1,223개와 외부 골격 폴드 5개를 고정하고 내부 3개 골격 폴드로 평균 MAE를 비교했다. 훈련 입력은 RDKit 설명자와 두 TD-DFT 에너지다. 독립 $S_1,T_1$ 및 공동 $C,G$를 평균 잔차, OLS, RF, ExtraTrees, CatBoost와 비교했다. 공동 모형은 $S_1=C+G/2$, $T_1=C-G/2$로 복원하며 $G$의 부호를 유지한다. 내부 선택은 CatBoost 공동 2개 폴드, ExtraTrees 공동 3개 폴드였다. 원본 전체 에너지 평가에는 공개 참조를 사용하고 로그를 확인한 범위를 별도로 표시했다. [모델 설정](energy_model_settings.json) · [중첩 선택](energy_model_inner_selection.csv)

| 모형 | $S_1$ MAE (eV) | $T_1$ MAE (eV) | $G$ MAE (eV) |
|---|---:|---:|---:|
| raw_td_dft | 0.474 | 0.494 | 0.405 |
| ols_joint_cg | 0.475 | 0.334 | 0.283 |
| catboost_joint_cg | 0.377 | 0.271 | 0.278 |
| extra_trees_independent_st | 0.382 | 0.263 | 0.285 |
| extra_trees_joint_cg | 0.377 | 0.263 | 0.273 |
| nested_energy_choice | 0.379 | 0.268 | 0.277 |

공동 중첩 모형과 공동 OLS의 간격 MAE 차이는 -0.0061 eV다. 고정 개발 OOF 오차를 골격 그룹으로 함께 재표집한 기술적 95% 구간은 [-0.0183, +0.0042] eV였다. [짝지은 오차 차이](energy_model_paired_uncertainty.csv)

동일한 개발 예측을 V0 양성 21개와 V4 양성 23개에 다시 채점했다. 거리, 임계값, 골격 다양성, 무작위, 내부 홀드 예측의 잔차 쌍을 사용한 에너지 통과 빈도를 비교했다. 통과 빈도는 기존 $f$ 예측을 고정한 조건에서 사용했다. 검증된 결합 $f$ 확률은 후속 단계다. 다음은 전체 개발 풀 $K=50$의 회수 수이며, $K=10,25,50,100$, 폴드별 예산 및 검증 공통 표본도 파일에 있다. [예산별 회수](budgeted_candidate_recovery.csv) · [임계값 비교](hard_threshold_candidate_recovery.csv) · [폴드별 척도](energy_rank_score_scale.csv)

| 선택 규칙 | V0 회수 | V4 회수 | V4 거짓 양성 |
|---|---:|---:|---:|
| raw_tddft_distance | 7.00 | 7.00 | 43.00 |
| prior_ols_distance | 5.00 | 4.00 | 46.00 |
| prior_rf_derived_distance | 4.00 | 3.00 | 47.00 |
| new_energy_with_fixed_ols_f_distance | 2.00 | 2.00 | 48.00 |
| new_energy_with_fixed_ols_f_diversity | 2.00 | 2.00 | 48.00 |
| new_energy_frequency_conditioned_on_fixed_f | 4.00 | 4.00 | 46.00 |
| random | 0.92 | 0.94 | 49.06 |

## 4. 양자화학 실행 환경

PySCF 2.15.1로 분자마다 결정 좌표와 최적화 좌표에 동일한 TD-DFT 설정을 적용했다. 최적화–결정 차이는 다음과 같다. ASIHOZ (PBE/def2-SVP) ΔS₁=-0.1483 eV, Δf₁=-0.0045, ΔT₁=-0.1146 eV, 간격 변화=-0.0338 eV. QIHFAQ (PBE/def2-SVP) ΔS₁=+0.1223 eV, Δf₁=+0.0107, ΔT₁=+0.0820 eV, 간격 변화=+0.0403 eV. 두 기하의 최저 에너지 순위를 비교했으며 파동함수나 NTO의 겹침은 미검증이다. PBE 파일럿은 원래 Gaussian M06-2X 및 ORCA SC-NEVPT2와 별도 프로토콜이다. [기하별 차이](pyscf_geometry_comparison.csv) · [PBE 원저](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.77.3865)

원본 로그와 원자 순서 및 좌표가 인쇄 정밀도에서 일치한 4개 기하에서 $S_1$의 PySCF–아카이브 차이를 계산했다. ASIHOZ 최적화 좌표 -0.873 eV, ASIHOZ 결정 좌표 -0.984 eV, QIHFAQ 최적화 좌표 -1.249 eV, QIHFAQ 결정 좌표 -1.704 eV. 엔진과 계산 프로토콜이 함께 달라졌다. [동일 좌표의 프로토콜 비교](pyscf_cross_protocol_comparison.csv)

ASIHOZ의 M06-2X 계산은 두 기하에서 SCF 수렴을 확인했으며, 약 6시간 후 TD-DFT 결과 없이 중단했다. SCF 체크포인트는 로컬에 보관했다. [계산 상태](independent_reference_calculation_manifest.json)

ORCA·Gaussian 설치와 두 방법의 일치 검증은 미완료다. 사전 등록한 독립 외부 후보 15개는 기존 해시와 선정 이유를 보존했고 신규 고충실도 참조값은 아직 없다. [실행 매니페스트](independent_reference_calculation_manifest.json)

## 5. 게이트

| 게이트 | 상태 | 내용 |
|---|---|---|
| G0 보존 | PASS | Phase 1·2·2.5 로컬 해시 대조 |
| G1 새 상태 파서 | PASS | 상태 ID 결합, 에너지 순위, 누락 표시 |
| G2 기존 19개 | PASS | 고정 root 추출 및 기존 직접 결과 19/19 재현 |
| G3 에너지 조건 | PASS | 고정 공개 에너지 기준 123개 |
| G4 P0 원본 검증 | PASS | 123/123 직접 판정 |
| G5 후보 판정 | PASS | 확인 사례와 조건부 후보 수 범위 산출 |
| G6 참조판 | PASS | V0–V3 분리 및 V4·V5 상태 |
| G7 에너지 모델 | PASS | 개발 1,223개 중첩 골격 평가 |
| G8 새 $f$ 모델 | BLOCKED | 개발에서 직접 확인 $f_1$ 102개, 0.05 근방 12개. 선택 편향과 영역 확인 필요 |
| G9 후보 예산 평가 | PARTIAL | 고정 $f$ 조합 평가 완료, 결합 $f$ 확률 보정 대기 |
| G10 독립 계산 | PARTIAL | 사전 등록 15개 보존, 실행 상태 `PYSCF_GEOMETRY_PILOT_EXECUTED`, 신규 고충실도 참조값 미확보 |
| G11 문서 | PASS | Term Paper v4, PPT v1.5 전체 16장 검토 |

기존 공개 358개는 새 모델 개발과 평가에서 제외했다. 강의 DB 인정 여부는 미확인이다. 원저 (>0.250)과 PSDI $>0.350$의 최초 모집 기준 차이는 실제 실행 근거가 필요하다. 원저자 문의 초안을 로컬에 갱신했다. [진동자 세기 학습 게이트](oscillator_model_gate.json) · [독립 계산 매니페스트](independent_reference_calculation_manifest.json) · [보존 증거](prior_integrity.json)

## 6. 연구 문서

- [Term Paper 초고 v4](term_paper_draft_v4.md) · [PPT 설계 v1.5](OLED_PPT_design_v1.5.md)
- [테스트 기록](validation.log) · [실행 해시](run_provenance.json)
