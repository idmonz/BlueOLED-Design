# Phase 2 실행 게이트와 근거

2026년 11월 27일 · 실행 ID `20261127-p2-01`

| 게이트 | 상태 | 검증 결과 및 남은 범위 |
|---|---|---|
| G1 기존 증거 보존 | PASS | Phase 1 원본 3개와 초기 보고서, 필수 평가 산출물을 이전 매니페스트 및 작업 전·후 SHA-256과 대조했다. [처음](phase1_integrity_before.json) · [마지막](phase1_integrity_after.json) |
| G2 선정 기준 불일치 재계산 | PASS | 원저 §2.1과 Fig. 2, PSDI v1–v3, Zenodo, 원본·정제·분할별 Decimal 판정, 경계행과 전환 ID를 보존했다. [규칙 출처](selection_rule_provenance.md) · [재계산](selection_threshold_recount.csv) · [바뀐 ID](selection_threshold_disagreement_ids.csv) |
| G3 저자 코드 및 모집 이력 | PARTIAL | 공개 main의 18개 commit, 4개 workflow 스크립트, PSDI 공개 버전 파일과 초기 포스터를 비교했다. 실제 모집 코드·시드·중간 목록·수렴 제외 명단, 초기 원고와 원저 SI 파일 미확보. [버전·Git 기록](selection_source_versions.json) |
| G4 두 분자 구조 원문과 식별 | PARTIAL | 두 구조 논문의 DOI, 원 연구 목적, 계산 아카이브의 refcode·SMILES·분자식을 확인했다. 원래 실험 CIF와 refcode의 개별 deposition 및 논문 번호 직접 대응은 미검증. [ASIHOZ](ASIHOZ_case_study.md) · [QIHFAQ](QIHFAQ_case_study.md) · [CIF 접근 기록](evidence/phase2_cif_access.log) |
| G5 전자 상태 및 기하 | PARTIAL | Gaussian과 정상 종료한 ORCA 원본에 대해 상태·전이 세기·전이 모멘트·SA-CASSCF 구성과 기하 차이를 감사했다. 새 교차 계산은 BLOCKED. 비교 NTO·CT/LE·전자와 정공 및 SOC 원인 검증은 미수행. [상태](candidate_state_comparison.csv) · [기하](candidate_geometry_comparison.csv) · [증거 매니페스트](quantum_chemistry_evidence_manifest.json) · [입력](quantum_inputs/README.md) |
| G6 전체 참조 후보 실패 분류 | PASS | 23/23 분자를 세 조건의 방법별 판정과 실패 조합으로 분류했다. 개발 21개·최초 평가 2개를 명시했다. [후보 분류](candidate_failure_taxonomy.csv) · [구조군](candidate_chemical_families.csv) · [부모 후보](parent_candidate_cards.md) |
| G7 물성별 완전 대입 | PASS | 8개 조합을 전체 및 각 분할에서 재계산했다. 간격만 대입하는 경우 전체 0/23을 확인했다. [진단](candidate_oracle_ablation.csv) |
| G8 기본 및 비선형 보정 | PASS | 1,223개 개발 표본에서 구조·TD-DFT 특징 및 비선형 Δ-learning을 실행했고, 회귀·일관성·경계·회수·순위·Pareto·불확실성 지표를 기록했다. 모델 채택은 별도 판단이며 이번 회수 결과는 채택을 뒷받침하지 않았다. [오차](property_metrics.csv) · [회수](model_candidate_recovery.csv) · [구간](uncertainty_coverage.csv) |
| G9 누출 및 재현성 감사 | PASS | 1,223개 개발 표본의 그룹 분리와 기존 358개 배제, 학습·내부 선택·구간 보정 분리를 검증했다. 독립 경로에서 모델을 재실행했고 출력 16개가 바이트 단위로 일치했다. 독립 외부 평가는 NOT_STARTED. [폴드](development_fold_manifest.csv) · [재실행](model_reproducibility.json) · [테스트 로그](phase2_validation.log) · [실행 증거 해시](run_provenance.json) |
| G10 Term Paper 및 PPT 설계 | PASS | 원본 보존 후 새 초고와 v1.3을 생성했고, 16장 전체의 메시지·근거·상태를 검토했다. [Term Paper v2](term_paper_draft_v2.md) · [발표 설계 v1.3](OLED_PPT_design_v1.3.md) |

## 로컬 재현

프로젝트 루트에서 기존 Phase 1 데이터와 `.venv`를 사용한다. 기본 출력은 이 실행 경로다. 다시 모델을 실행하면 동일 실행 경로의 Phase 2 출력이 재생성된다. 새 실행을 보존하려면 `--run phase2/새-실행-ID`와 별도 원본 근거 폴더를 사용한다. 공개 API 메타데이터와 다운로드 파일의 예상 경로는 각각의 소스 모듈과 파일 인벤토리에 있다.

```powershell
$phase2Python = '.\.venv\Scripts\python.exe'
& $phase2Python -m blueoled.phase2.common
& $phase2Python -m blueoled.phase2.selection
& $phase2Python -m blueoled.phase2.source_versions
& $phase2Python -m blueoled.phase2.candidates
& $phase2Python -m blueoled.phase2.liverpool
& $phase2Python -m blueoled.phase2.psdi_artifacts
& $phase2Python -m blueoled.phase2.geometry
& $phase2Python -m blueoled.phase2.orca_evidence
& $phase2Python -m blueoled.phase2.models
& $phase2Python -m blueoled.phase2.figures
& $phase2Python -m blueoled.phase2.provenance
& $phase2Python -m unittest discover -s tests -v
```

실행 환경은 Windows CPU, Python 3.12.14, NumPy 2.3.5, pandas 3.0.1, RDKit 2026.09.2, scikit-learn 1.9.1, PyArrow 26.0.1이다. 원격 ORCA·Gaussian 원본은 다운받아 감사했다. 로컬 명령 경로에서 ORCA, Gaussian, NWChem, Psi4 실행 파일을 찾지 못했다. [환경과 해시](run_provenance.json) · [ORCA 획득 검증](evidence/psdi_artifact_checksums.json) · [Gaussian ZIP 발췌 검증](evidence/liverpool_log_inventory.json)
