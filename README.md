# BlueOLED-Design

## 최신 제출본 v2.1

간격 오차 보정에서 시작해 후보 회수 실패, 전이의 전자 상태 검증, 후보 재판정과 통제 순위 비교로 이어지는 최종 보고서다. 발표와 보충자료를 함께 확인할 수 있다.

| 제출 및 검증 자료 | 내용 |
|---|---|
| [Term Paper v2](submission_final/BlueOLED_Term_Paper_Final_v2.md) | 이론, DB 감사, 실제 학습 방법, 결과와 후속 연구 |
| [PowerPoint](submission_final/BlueOLED_Presentation_Final_v2.pptx) · [슬라이드 PDF](submission_final/BlueOLED_Presentation_Final_v2.pdf) | 16장 발표와 검증 근거 |
| [보충자료 PDF](submission_final/supplementary_materials.pdf) · [V4 전체표](submission_final/v4_candidate_table.csv) | 25개 후보 구조·물성·원본 근거, 모델 지표 및 문헌 목록 |
| [대본](submission_final/presentation_script_10min_v2.md) · [구두시험 학습서](submission_final/oral_exam_study_guide_v2.md) · [54문항](submission_final/oral_exam_question_bank_v2.md) | 발표와 구두 설명 연습 |
| [최종 감사](submission_final/final_revision_audit.md) · [제출 상태](submission_final/submission_readiness_v2.json) | 수치·렌더 검증과 제출 준비 기록 |

전체 파일과 이전 버전은 [제출 자료 안내](submission_final/README.md)에서 찾을 수 있다.

청색 TADF 발광분자의 계산 선별, 전자 상태 대응, 다중 충실도 물성 예측을 연구한다. 공개 저장소에는 프로젝트 코드, 연구보고서, 검증표와 파생 실험 결과를 제공한다. [전자 상태 대응 감사](phase2_5/20261127-p25-01/state_alignment_audit_report.md)

## 처음 읽을 자료

| 자료 | 내용 |
|---|---|
| [Phase 2.6 보고서](phase2_6/20261127-p26-01/state_alignment_audit_report_v2.md) | 상태 파서, 후보 검증 범위, 에너지 예측과 예산별 탐색 |
| [직접 후보 판정표](phase2_6/20261127-p26-01/candidate_verification_status.csv) | P0 123개와 각 분자의 근거 수준 |
| [V4 계산 후보](phase2_6/20261127-p26-01/candidate_verified_v4.csv) | P0 전수 감사에서 확인한 25개 후보 |
| [상태별 Parquet](phase2_6/20261127-p26-01/state_resolved_transitions.parquet) | 방법, root, 전이, 에너지, 원본 SHA-256 및 로그 줄 |
| [Phase 2 보고서](phase2/20261127-p2-01/phase2_research_report.md) | SC-NEVPT2 기준의 물성 보정 및 후보 회수 |
| [Phase 2.5 보고서](phase2_5/20261127-p25-01/state_alignment_audit_report.md) | 공개 라벨, 가상 교환 및 로그 검증 참조판 |
| [상태 레코드 파서](blueoled/state_resolved/state_resolved_parser.py) | 에너지와 전이를 root로 결합하고 에너지 순위를 부여 |
| [공식 데이터와 체크섬](data/data_manifest.json) | Zenodo, Liverpool, PSDI 버전, 라이선스 및 다운로드 URL |

상태 파서의 유닛 테스트는 외부 데이터 없이 `python -m unittest discover -s tests/state_parser_tests -v`로 실행할 수 있다.

## Phase 2.6 결과의 검산

```sh
python -m pip install -r requirements.txt -r phase2_6/requirements-models.txt
python -m unittest discover -s tests/state_parser_tests -v
python -m unittest discover -s tests -p test_phase26.py -v
python -m blueoled.state_resolved.restore_log SAJQUP
python -m blueoled.state_resolved.state_resolved_parser downloaded_logs/SAJQUP.out
```

로그 매니페스트는 공식 URL, 원본 체크섬, 로컬 보관 경로(`local_log`), 검증 여부를 포함한다. 전체 재계산은 작업용 복제본에 원본 CSV, 해당 ORCA 로그와 Liverpool의 Gaussian 멤버를 복원한 뒤 `blueoled.state_resolved.acquisition`, `audit`, `energy_model`, `screening`, `report` 모듈 순서로 실행한다. [로그 매니페스트](phase2_6/20261127-p26-01/quantum_log_acquisition_manifest.json) · [Liverpool 멤버](phase2/20261127-p2-01/evidence/liverpool_log_inventory.json)

코드 실행 없이 공개 결과를 확인하려면 에너지 예측, 예산별 후보 회수, 참조판, 양자화학 실행 매니페스트를 읽을 수 있다. [에너지 OOF 예측](phase2_6/20261127-p26-01/energy_model_oof.csv) · [예산별 회수](phase2_6/20261127-p26-01/budgeted_candidate_recovery.csv) · [참조판](phase2_6/20261127-p26-01/reference_version_manifest.json) · [양자화학 실행 매니페스트](phase2_6/20261127-p26-01/independent_reference_calculation_manifest.json)

[Term Paper v4](phase2_6/20261127-p26-01/term_paper_draft_v4.md) · [PPT 설계 v1.5](phase2_6/20261127-p26-01/OLED_PPT_design_v1.5.md)

PySCF 파일럿은 `python -m pip install -r requirements.txt -r phase2_6/requirements-quantum.txt`로 의존성을 설치한 뒤 `python -m blueoled.state_resolved.quantum_pilot water`로 확인한다. 기본 설정은 M06-2X/def2-SVP다. 간이 기하 비교에서 사용한 PBE/def2-SVP 설정은 `--protocol pbe-pilot`로 선택한다. 같은 입력·설정의 로컬 SCF 체크포인트가 있으면 `--resume`을 사용할 수 있다. [양자화학 입력](phase2/20261127-p2-01/quantum_inputs/README.md)

동일 좌표의 원본–파일럿 비교는 로컬에 아카이브를 복원한 뒤 `python -m blueoled.state_resolved.cross_protocol`로 검산한다. [좌표 대조와 프로토콜별 에너지](phase2_6/20261127-p26-01/pyscf_cross_protocol_comparison.csv)

## 재현

Python 3.12에서 실행했다. 아래 명령은 PowerShell을 사용한다.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m blueoled.acquire
.\.venv\Scripts\python.exe -m blueoled.audit
.\.venv\Scripts\python.exe -m blueoled.experiment freeze
.\.venv\Scripts\python.exe -m blueoled.experiment run
.\.venv\Scripts\python.exe -m blueoled.compare_publication
.\.venv\Scripts\python.exe -m blueoled.figures
.\.venv\Scripts\python.exe -m blueoled.structure_development
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

첫 원본 수집에는 공식 URL의 curl 다운로드를 검증·등록하는 `--staged` 모드를 사용했다. 일반 실행은 공식 엔드포인트와 API에서 병렬로 원본을 확보하며, 이미 저장한 파일은 체크섬과 스키마를 다시 확인한다. 잠금에 포함된 입력·설정이 바뀌면 별도 실험 버전이 필요하다.

## 연구 기록

- [원본·체크섬](data/data_manifest.json)과 [교차 감사](results/data_audit.json)
- [분할과 조건](results/analysis_lock.json), [모델 지표](results/model_metrics.csv), [후보 회수](results/candidate_recovery.csv)
- [짝 데이터 후보](results/paired_candidate_shortlist.csv), [Liverpool 선별](results/parent_tddft_candidates.csv), [음의 간격 탐색군](results/invest_exploratory.csv)
- [문헌 45편](research/literature/literature_matrix.csv)
- [논문별 근거](wiki/papers/index.md), [데이터와 물성 정의](wiki/datasets/organic_semiconductors.md), [보정과 분할](wiki/methods/calibration_and_screening.md)
- [Term Paper 초고 v3](phase2_5/20261127-p25-01/term_paper_draft_v3.md)와 [PPT 설계 v1.4](phase2_5/20261127-p25-01/OLED_PPT_design_v1.4.md)

`python -m blueoled.literature`는 서지 확인과 유럽 PMC 공개 원문 확보를 재현한다. 원문 파일을 갖춘 다음 `python -m blueoled.core_review`로 열람 범위를 문헌 목록에 반영할 수 있다. [핵심 문헌 검토](research/literature/core_reading_notes.md)에 추가 원문과 보충자료 범위를 기록했다. 원본 CSV, 로컬 원문과 가상환경은 작업 폴더에 보관한다.

Liverpool의 다수 화학분자와 잠금 평가에서 사용한 양성 수는 서로 다른 분모다. SC-NEVPT2는 계산 참조로 사용했다. 제출용 결과의 범위는 고정 골격 분할과 수직 여기 물성에 한정된다.

## 데이터 출처와 재현 범위

원본 CSV와 대용량 ORCA·Gaussian 로그는 공식 저장소에서 받는다. 과거 매니페스트와 일부 문서 링크는 로컬 전용 증거를 가리킨다. 기존 연구 전체 테스트에는 원본과 로컬 증거가 필요하다. [Zenodo v1, CC BY 4.0](https://zenodo.org/records/19548907) · [Liverpool DataCat 1472, CC BY 3.0](https://datacat.liverpool.ac.uk/1472/) · [PSDI BenchmarkSet1500 v3](https://data-collections.psdi.ac.uk/api/records/ffxg4-z2e65)
