# BlueOLED-Design Phase 2 연구 보고서

2026년 11월 27일 · 실행 ID `20261127-p2-01` · 2026년 12월 10일 Term Paper 제출 근거

## 연구 질문과 결론

Phase 1의 골격 홀드아웃 358개에서 간격 보정은 SC-NEVPT2 대비 MAE를 0.386에서 0.282 eV로 줄였다. 세 물성 선별에서는 참조 양성 두 개를 모두 놓쳤다. Phase 2의 전체 짝 표본 1,581개를 기술 분석한 결과, 참조 양성 23개 중 TD-DFT의 oscillator strength 기준에서 22개가 탈락했다. 간격에 참조값을 대입해도 회수는 0/23이었다. 개발 표본 1,223개 내부에서 물성별 비선형 보정의 평균 오차가 감소했으나, 내부 MAE로 선정된 모형의 세 물성 후보 회수는 0/21이었다. 현재 결과는 계산 프로토콜 간 차이와 후보 탐색의 한계를 다룬다. [첫 실행](../../research/first_run_report.md) · [후보 분류](candidate_failure_taxonomy.csv) · [개발 평가](model_candidate_recovery.csv)

## 표본 선정 감사

A는 S₁−T₁ < 0.275 eV다. B는 S₂−S₁ < 0.250 eV에 더해 f₂−5f₁이 밝기 경계를 넘는 조건이다. 원저 §2.1과 Fig. 2는 그 경계를 >0.250으로, PSDI 공개 버전 세 개는 >0.350으로 기술한다. 공개 PSDI 세 버전의 비교에서 정렬 후 구조 ID 1,581개와 비교 물성 값이 일치했다. Zenodo 설명과 저자의 초기 학회 포스터는 이 모집 단계의 밝기 경계를 제시하지 않는다. 초기 논문 원고, 실제 선별 스크립트, 무작위 시드와 ID, 계산 수렴 제외 명단은 확보하지 못했다. 공개 Git 이력에서는 입력 생성, 오류 처리, 결과 추출까지 확인했다. [원저](https://strathprints.strath.ac.uk/97072/) · [PSDI 버전 API](https://data-collections.psdi.ac.uk/api/records/ffxg4-z2e65/versions) · [저자 저장소](https://github.com/OrganicAI-Lab/PSDI_Benchmark_Set_1500) · [출처 감사](selection_rule_provenance.md)

| 모집단 | 분모 | >0.250 A∪B | >0.350 A∪B | 탈락으로 바뀐 수 |
|---|---:|---:|---:|---:|
| Liverpool 원본 행 | 48,182 | 3,057 | 2,775 | 282 |
| Liverpool 연결성 대표 | 47,327 | 2,999 | 2,719 | 280 |
| Zenodo 짝 표본 | 1,581 | 1,396 | 1,256 | 140 |

원본 문자열을 Decimal로 읽었고, 엄격 부등호에 걸린 행을 따로 보존했다. 두 밝기 경계 모두 A∩B는 0이었다. Zenodo에서 A∪B 바깥은 185개와 325개였다. 선정에 사용한 표본과 현재 공개 CSV가 동일하고, A∪B를 벗어난 행은 모두 원저가 보고한 186개의 무작위 추출에서만 왔다고 가정하면 185개는 소수 중복과 양립하고 325개는 186개로 설명할 수 없다. 실제 실행 임계값과 표본별 선정 근거는 여전히 미확인이다. [재계산](selection_threshold_recount.csv) · [모든 전환 ID](selection_threshold_disagreement_ids.csv) · [경계행](selection_threshold_boundaries.csv) · [버전과 Git 증거](selection_source_versions.json)

## 두 사례의 구조와 전자 상태

| CSD refcode | TD-DFT S₁ / f₁ / ΔEₛₜ | SC-NEVPT2 대각 S₁ / f₁ / ΔEₛₜ | TD-DFT 탈락 | 중원자 RMSD |
|---|---|---|---|---:|
| ASIHOZ | 3.2316 / 0.001100 / 0.2689 | 2.973 / 0.065099 / 0.169 | ΔEₛₜ, S₁, f₁ | 0.331 Å |
| QIHFAQ | 3.5182 / 0.003500 / 0.1709 | 3.185 / 0.074711 / 0.048 | S₁, f₁ | 0.293 Å |

에너지는 eV, f₁은 무차원이다. Liverpool 공식 ZIP의 해당 Gaussian 로그와 PSDI의 최적화 XYZ 및 ORCA 로그를 확보했다. PSDI에서 제공한 MD5와 일치한 ORCA 출력은 ASIHOZ 47,573,262바이트, QIHFAQ 172,151,529바이트다. TD-DFT와 SA-CASSCF·대각 SC-NEVPT2의 S₁/S₂/T₁/T₂ 및 f₁/f₂를 CSV 정밀도에서 재현했다. 원래 Gaussian 입력 좌표와 최적화 좌표를 연결성 기반으로 매핑해 결합 길이, 비틀림, 결합 길이 교대, 고리 평면성을 기록했다. [Liverpool 원본](https://datacat.liverpool.ac.uk/1472/) · [ASIHOZ 계산 레코드](https://data-collections.psdi.ac.uk/api/records/saaj0-cnd35) · [QIHFAQ 계산 레코드](https://data-collections.psdi.ac.uk/api/records/9vxfv-36t78) · [체크섬](evidence/psdi_artifact_checksums.json) · [상태표](candidate_state_comparison.csv) · [기하](candidate_geometry_items.csv)

두 분자의 S₁·S₂에서 CSV의 SC-NEVPT2 oscillator strength는 SA-CASSCF 전이 쌍극자에 대각 NEVPT2 전이 에너지를 적용한 출력과 일치했다. 예를 들어 ASIHOZ S₁은 동일한 전이 쌍극자 제곱 0.89385 au²에서 에너지가 4.606560에서 2.972713 eV로 바뀌며, 에너지와 f의 비율은 모두 0.645322다. QIHFAQ S₁에서도 공통 제곱값 0.95736 au²와 비율 0.753477을 확인했다. QD-NEVPT2는 별도의 혼합 스펙트럼을 출력한다. 다중참조 상태 내 triplet root 순서 변화와 SA-CASSCF의 주요 CI 구성 및 출력된 활성공간 밀도 고윳값을 보존했다. [세 스펙트럼](candidate_orca_dipoles.csv) · [전이 세기 출처](candidate_oscillator_provenance.csv) · [상태 순서](candidate_orca_energies.csv) · [CI 구성](candidate_casscf_ci_weights.csv)

확인한 광학적 차이는 TD-DFT의 S₁ 전이가 약하다는 관찰과 공개 SC-NEVPT2 값의 생성 방식이다. 두 프로토콜의 기하, 기저, 전자구조 방법이 동시에 달라 TD-DFT와 다중참조 사이의 차이에 대한 개별 기여는 분리하지 못했다. 개별 분자의 CIF와 논문 내 화합물 번호, 상태를 대응시킨 NTO·전자/정공 분포·CT/LE·SOC는 추가 증거가 필요하다. Gaussian·ORCA 교차 계산 입력을 작성했다. 현재 환경의 실행 엔진을 찾지 못해 새 계산은 BLOCKED다. 이온 환경, 합성 안정성과 발광·소자 특성은 미확인이다. [ASIHOZ 문헌과 사례](ASIHOZ_case_study.md) · [QIHFAQ 문헌과 사례](QIHFAQ_case_study.md) · [증거 매니페스트](quantum_chemistry_evidence_manifest.json) · [교차 계산 입력 안내](quantum_inputs/README.md)

부모 DB의 계산 후보 GITWEO·MUKJOR·VUYYIA는 별도 카드에 정리했다. GITWEO와 VUYYIA의 구조 원전 DOI를 확인했다. MUKJOR의 원본 CSV에는 DOI가 없고 별도 계산 연구의 보충자료에서 refcode를 확인했다. [부모 후보 카드](parent_candidate_cards.md) · [검증된 SMILES 그림](candidate_structures.png)

## 23개 후보의 탈락과 물성별 완전 대입

일반 선별은 0≤ΔEₛₜ≤0.20 eV, 수직 S₁ 2.7–3.2 eV, f₁≥0.05를 고정했다. 음의 ΔEₛₜ는 계산값과 모델 평가에 유지했고, 일반 TADF 조건에서만 제외했다. 참조 양성 23개는 개발 21개와 기존 홀드아웃 2개로 구성됐다.

| TD-DFT 탈락 조합 | 전체 | 개발 | 기존 홀드아웃 |
|---|---:|---:|---:|
| ΔEₛₜ만 또는 S₁만 | 0 | 0 | 0 |
| f₁만 | 2 | 2 | 0 |
| ΔEₛₜ + S₁ | 1 | 1 | 0 |
| ΔEₛₜ + f₁ | 7 | 7 | 0 |
| S₁ + f₁ | 5 | 4 | 1 |
| 세 물성 | 8 | 7 | 1 |

전체 23개 중 ΔEₛₜ, S₁, f₁ 실패는 각각 16, 14, 22개로 중복된다. RDKit 방향족 고리 구분으로는 heteroaromatic 590개 중 10개, 비축합 또는 기타 탄소 방향족 범주 669개 중 11개가 참조에서 통과했다. f₁ 단독 실패 2개는 모두 heteroaromatic이었다. 분자에 별도의 이종원자나 비방향족 고리가 있어도 주어진 우선순위로 범주를 정했다. 표본 수가 작아 구조군별 인과관계는 판단하지 않았다. [조합 집계](candidate_failure_summary.csv) · [골격 및 구조군](candidate_chemical_families.csv) · [분류 코드](../../blueoled/phase2/candidates.py)

| 참조값으로 완전 대입한 물성 | 회수 / 23 | 거짓 양성 |
|---|---:|---:|
| 없음 | 0 | 0 |
| ΔEₛₜ | 0 | 0 |
| S₁ | 0 | 2 |
| f₁ | 2 | 13 |
| ΔEₛₜ + S₁ | 1 | 2 |
| ΔEₛₜ + f₁ | 9 | 9 |
| S₁ + f₁ | 7 | 1 |
| 세 물성 | 23 | 0 |

이 실험은 지정한 물성에 참조값을 넣고 나머지는 TD-DFT에 고정한 진단이다. 전역적으로 가능한 모든 모델의 회수율 상한이나, 이미 알려진 두 홀드아웃 사례에 대한 새 예측 성능으로 일반화할 수 없다. [분할별 대입 실험](candidate_oracle_ablation.csv)

## 개발 내부 모델 성능

시드 42의 그룹 외부 5-fold를 공유했고, 모델 선택에는 각 학습 fold 내부의 그룹 3-fold만 사용했다. Phase 1의 동일 연결성, Bemis–Murcko 및 비고리 유사도 그룹을 재사용했다. OLS는 최소제곱으로 절편과 기울기를 적합했다. RF는 descriptor, Morgan, 결합, TD-DFT만, 구조+TD-DFT를 비교했다. 비선형 대안으로 ExtraTrees를 실행했다. 다중 목표 공동 적합 및 별도 전자구조 특징은 이번 비교에서 실행하지 않았다. 고충실도 값은 학습 표적과 내부 평가에만 사용했다. RF/ExtraTrees 잔차의 f₁은 로그 척도로 적합하고 예측에 하한 0을 적용했다. 1을 넘는 값은 보존했다. 자세한 회귀 및 분할별 수치는 산출물에 있다. [모델 설정](model_phase2_settings.json) · [폴드 명세](development_fold_manifest.csv) · [회귀 지표](property_metrics.csv) · [골격별 오차](scaffold_property_metrics.csv)

| 개발 OOF 모델 | S₁ MAE (eV) | T₁ MAE (eV) | f₁ MAE | 직접 ΔEₛₜ MAE (eV) | 유도 ΔEₛₜ MAE (eV) |
|---|---:|---:|---:|---:|---:|
| 원본 TD-DFT | 0.474 | 0.494 | 0.218 | 0.405 | 0.405 |
| RF 잔차, descriptor+TD-DFT | 0.377 | 0.262 | 0.176 | 0.272 | 0.280 |
| 내부 MAE 선택 | 0.386 | 0.269 | 0.190 | 0.280 | 0.292 |

descriptor+TD-DFT RF는 공통 외부 폴드 결과를 모은 기술 비교에서 가장 낮은 MAE를 보였다. 사전에 지정한 OLS, 결합 RF 잔차, 결합 ExtraTrees 잔차 중 내부 검증으로 선택한 조합은 모든 물성 및 fold에서 결합 RF 잔차였다. 그 조합은 직접 간격과 유도 간격 선별에서 모두 0/21을 회수했고 거짓 양성은 각각 4개와 5개였다. 별도 OLS의 직접 간격 비교는 9/21 회수, 거짓 양성 93개, 거짓 음성 12개, Precision 8.8%였다. 그룹 부트스트랩 95% Recall 구간은 23.5–66.7%였다. OLS에서 S₁−T₁을 사용하면 0/21이며 직접/유도 간격 부호가 493/1,223개에서 달랐다. [내부 선택](nested_model_selection.csv) · [물리 일관성](physical_consistency.csv) · [후보 회수](model_candidate_recovery.csv)

f₁ 참조값 0.025–0.075 구간의 150개 중 양성 59개에서 원본은 6개, descriptor+TD-DFT RF 잔차는 33개를 회수했다. 두 조건을 추가하면 이 RF의 회수는 직접 간격 0/21, 유도 간격 1/21이었다. 상위 25개 순위에서 Morgan+TD-DFT RF 잔차는 5/21, 원본은 4/21을 회수했다. 상위 50개에서는 직접 간격 ExtraTrees 잔차가 8/21, 원본이 7/21이었다. 기준 S₁ 창 안에서 작은 비음수 간격과 큰 f₁의 참조 Pareto 10개 중 최고 중복은 1개였다. 개발 비교와 현재 순위 규칙에서는 독립 검증으로 가져갈 선별 모델을 채택하지 않았다. [f₁ 경계 진단](f1_threshold_metrics.csv) · [순위](candidate_rankings.csv) · [Pareto](pareto_metrics.csv) · [후보 회수 그림](phase2_candidate_recovery.png)

ExtraTrees의 별도 그룹 conformal 90% 명목 구간은 물성별 외부 폴드 그룹 경험적 커버리지 S₁ 90.6%, T₁ 88.9%, f₁ 89.2%, 직접 간격 91.4%였다. 직접 간격 구간의 평균 폭은 약 1.47 eV여서 0.20 eV 선별 창에서 보수적이다. 최대 학습 Morgan 유사도 구간별 결과도 보존했다. 이 적용 가능 범위는 개발 스냅샷의 경험적 성질로 해석한다. [구간 커버리지](uncertainty_coverage.csv) · [개별 구간](uncertainty_intervals.csv) · [유사도별 평가](applicability_metrics.csv)

## 범위와 후속 질문

기존 358개는 선별 카운트, 실패 사례 기술 및 원자료 대조에만 포함했다. 새 모델 비교, 피처 구축, 적합, 선택 및 불확실성 보정은 모두 1,223개 개발 표본에서 수행했다. 기존 잠금 평가는 보존했고 Phase 2의 신규 외부 일반화 검증은 미수행이다. 교수님의 DB 인정 여부는 미확인이다. Phase 2 증거를 Term Paper 초고 v2와 발표 설계 v1.3에 반영했다. [검증 상태](phase2_status.md) · [Term Paper](term_paper_draft_v2.md) · [발표 설계](OLED_PPT_design_v1.3.md)

별도 경로에서 학습부터 재실행했고 모델이 만든 16개 CSV·JSON이 첫 실행과 바이트 단위로 일치했다. [모델 재실행](model_reproducibility.json) · [Decimal 코드](../../blueoled/phase2/selection.py) · [양자 로그 분석](../../blueoled/phase2/orca_evidence.py) · [모델 코드](../../blueoled/phase2/models.py) · [검증 로그](phase2_validation.log)

두 기하에서 동일 기저·활성공간의 상태를 대응시키면 S₁ 전이 쌍극자 차이의 기하와 전자구조 기여를 구분할 수 있는가? S₁과 T₁ 예측에 물리 제약을 두고 선별 순위와 불확실성을 직접 최적화하면, 같은 추가 계산 예산에서 더 많은 양성을 회수하는가? 이 두 질문은 제출 후의 독립 신규 참조군에서 검증한다. Pareto 최적화와 분자 역설계는 독립 검증 결과를 근거로 확장한다.
