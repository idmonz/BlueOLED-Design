# 청색 TADF 계산 선별의 전자 상태 대응과 물리 일관 에너지 예측

BlueOLED-Design Term Paper 초고 v4 · 2026년 11월 28일 갱신 · 12월 10일 제출

## 초록

계산 기반 TADF 후보 판정에서 에너지와 진동자 세기의 원래 전자 상태를 연결하는 절차를 검증했다. 공식 ORCA 원본 19개와 고정 root 추출을 재현한 뒤 후보 관련 아카이브를 추가 감사했다. 공개 에너지 조건 123개 가운데 123개를 직접 판정해 후보 25개와 부적합 98개를 확인했다. 개발 1,223개에서 에너지 중심과 부호 있는 간격을 공동으로 예측한 중첩 모형은 간격 MAE를 0.405 eV에서 0.277 eV로 낮췄다. 원본 TD-DFT 거리 순위는 V4 상위 50개에서 7개를 회수했고 새 에너지와 고정 진동자 세기를 결합한 거리 순위는 2개를 회수했다.

## 1. 문제와 배경

청색 TADF 계산 후보 탐색에서는 작은 단일항–삼중항 간격, 수직 $S_1$ 에너지, 진동자 세기를 함께 살핀다. 실제 발광과 RISC는 상태 성격, 환경 및 진동·스핀 결합도 고려해야 한다. Phase 1의 기존 358개 평가에서 간격 보정은 MAE를 0.386에서 0.282 eV로 낮췄고 세 물성 후보 두 개를 놓쳤다. Phase 2.5 독립 재분석은 전체 1,581개에서 311개의 명확한 교차 신호를 찾아, 전이 상태 라벨의 물리적 의미를 점검하는 계기가 됐다. [Zollner·Nematiaram 2026](https://strathprints.strath.ac.uk/97072/) · [이전 초고 v3](../../phase2_5/20261127-p25-01/term_paper_draft_v3.md) · [문헌 조사](../../research/literature/literature_matrix.csv)

## 2. 방법

Zenodo v1 및 PSDI v3에서 동일 CSD refcode와 영구 출처를 기록하고, 공개 3자리 기준 $0\le G\le0.20$ eV 및 $2.7\le S_1\le3.2$ eV를 유리수 비교로 적용했다. 전이 세기 경계는 $f_1\ge0.05$다. 모집 경계 $f_2-5f_1>0.250$과 $>0.350$의 기록 차이에 대한 초기 모집 스크립트와 난수 기록은 미확인이다. [Zollner·Nematiaram 2026](https://strathprints.strath.ac.uk/97072/) · [공개 Zenodo](https://zenodo.org/records/19548907) · [PSDI v3](https://data-collections.psdi.ac.uk/api/records/ffxg4-z2e65)

원저의 고정 root 추출 코드를 실행해 기존 19개를 재현하고, 상태 등록 파서로 에너지와 전이를 방법, 초기 상태, 다중도와 root에 맞춰 결합했다. 이 레코드를 에너지로 정렬한다. 인쇄값의 정밀도를 고려해 길이 게이지 $f=(2/3)E_\mathrm{Ha}|\mu|^2$ 관계를 검사했다. 확대 검증은 공식 MD5, 크기, SHA-256을 사용했다. 원본, 가상 교환, 검증 반영판 및 직접 검증값을 분리했다. [저자 코드](https://github.com/OrganicAI-Lab/PSDI_Benchmark_Set_1500/blob/fb0ece43a3420306250f60330b0accab21cecc84/4_cclib.py) · [라벨 신뢰도](reference_label_confidence.csv) · [상태 레코드](state_resolved_transitions.parquet)

개발 1,223개의 이전 골격 외부 5-fold에 내부 3-fold를 적용했다. 설명자와 TD-DFT 에너지로 평균 잔차, OLS, RF, ExtraTrees, CatBoost를 비교했다. 독립 $S_1,T_1$과 $C=(S_1+T_1)/2, G=S_1-T_1$ 공동 회귀를 비교하며 $C,G$에서 예측 에너지를 복원했다. 신규 $f$ 모형 학습은 직접 확인 자료의 규모와 선택 편향 때문에 보류했다. 순위 실험에서는 기존 개발 예측의 $f$를 고정했다. [에너지 설정](energy_model_settings.json) · [학습 게이트](oscillator_model_gate.json)

## 3. 결과

기존 공식 ORCA 19개에서 13개 교차와 QIBKER 판정이 재현됐다. QIBKER에서 공개 $f_1=0.012313863$은 root 1에 대응했고 기하가 고정된 같은 대각 출력의 최저 단일항은 root 2이며 $f=0.073378726$이다. 대각 QIBKER $S_1$은 2.716 eV인 데 비해 별도 QD-NEVPT2 스펙트럼에서는 2.678 eV로 색 지표 아래였다. 같은 상태 정렬과 계산 프로토콜 선택 모두 선별 결과에 영향을 준다. [QIBKER 원본](https://data-collections.psdi.ac.uk/records/t9g3q-awv64) · [19개 재현](phase25_independent_reproduction.csv)

공개 에너지 조건 표본 123/123개에서 후보 25개와 부적합 98개를 직접 확인했다. 고정한 공개 에너지 조건에서 후보 **25개**를 V4에 확정했다. V0에서 V4로 갱신하면서 4개가 추가됐고 2개가 제외됐다. 공개 23개, 가상 교환 24개, 이전 보정판 25개, 이 실행에서 확인한 변경 반영판 25개를 구분한다. [후보 변화](candidate_membership_changes.csv) · [참조판](reference_version_manifest.json) · [V4 후보](candidate_verified_v4.csv)

| 모형 | $S_1$ MAE (eV) | $T_1$ MAE (eV) | $G$ MAE (eV) |
|---|---:|---:|---:|
| raw_td_dft | 0.474 | 0.494 | 0.405 |
| ols_joint_cg | 0.475 | 0.334 | 0.283 |
| catboost_joint_cg | 0.377 | 0.271 | 0.278 |
| extra_trees_independent_st | 0.382 | 0.263 | 0.285 |
| extra_trees_joint_cg | 0.377 | 0.263 | 0.273 |
| nested_energy_choice | 0.379 | 0.268 | 0.277 |

중첩 선택은 전체 외부 폴드에서 공동 $C,G$를 선택했다. 개발 풀에서 $K=50$을 적용하면 V4의 참조 양성은 23개다. 원본 거리 순위는 7개, 공동 에너지와 고정 $f$ 거리 순위는 2개, 기존 $f$에 조건부 에너지 통과 빈도를 적용한 순위는 4개를 회수했다. 이 비교의 평가 범위는 개발 표본이다. [예산 평가](budgeted_candidate_recovery.csv) · [전체 지표](energy_model_metrics.csv)

## 4. 한계와 결론

에너지를 보정하는 연구와 전이 상태를 검증하는 연구는 병행할 수 있다. 후보 회수에는 에너지와 전이 세기의 결합 오차가 함께 관여했다. 현재 자료는 후보 변화에 맞춰 원본을 우선 검증해 모집단 오류율 추정과 신규 $f$ 모델 평가에는 편향이 있다. 검증된 참조판을 확장하고 같은 기하의 전자 상태 대응을 확인한 뒤 $f$ 직접 회귀와 전이 쌍극자 기반 회귀를 비교한다. 기존 독립 15개는 계산 절차 파일럿이며, 강의 DB 인정 여부는 미확인이다. [연구보고서](state_alignment_audit_report_v2.md) · [독립 참조 등록](independent_reference_calculation_manifest.json) · [발표 설계 v1.5](OLED_PPT_design_v1.5.md)

PySCF 2.15.1로 분자마다 결정 좌표와 최적화 좌표에 동일한 TD-DFT 설정을 적용했다. 최적화–결정 차이는 다음과 같다. ASIHOZ (PBE/def2-SVP) ΔS₁=-0.1483 eV, Δf₁=-0.0045, ΔT₁=-0.1146 eV, 간격 변화=-0.0338 eV. QIHFAQ (PBE/def2-SVP) ΔS₁=+0.1223 eV, Δf₁=+0.0107, ΔT₁=+0.0820 eV, 간격 변화=+0.0403 eV. 두 기하의 최저 에너지 순위를 비교했으며 파동함수나 NTO의 겹침은 미검증이다. PBE 파일럿은 원래 Gaussian M06-2X 및 ORCA SC-NEVPT2와 별도 프로토콜이다. [기하별 차이](pyscf_geometry_comparison.csv) · [PBE 원저](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.77.3865)

원본 로그와 원자 순서 및 좌표가 인쇄 정밀도에서 일치한 4개 기하에서 $S_1$의 PySCF–아카이브 차이를 계산했다. ASIHOZ 최적화 좌표 -0.873 eV, ASIHOZ 결정 좌표 -0.984 eV, QIHFAQ 최적화 좌표 -1.249 eV, QIHFAQ 결정 좌표 -1.704 eV. 엔진과 계산 프로토콜이 함께 달라졌다. [동일 좌표의 프로토콜 비교](pyscf_cross_protocol_comparison.csv)

ASIHOZ의 M06-2X 계산은 두 기하에서 SCF 수렴을 확인했으며, 약 6시간 후 TD-DFT 결과 없이 중단했다. SCF 체크포인트는 로컬에 보관했다. [계산 상태](independent_reference_calculation_manifest.json)
