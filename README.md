# BlueOLED-Design

청색 TADF 발광분자의 계산 선별, 전자 상태 대응, 다중 충실도 물성 예측을 연구한다. 공개 저장소에는 프로젝트 코드, 연구보고서, 검증표와 파생 실험 결과를 제공한다. [전자 상태 대응 감사](phase2_5/20261127-p25-01/state_alignment_audit_report.md)

## 처음 읽을 자료

| 자료 | 내용 |
|---|---|
| [Phase 2 보고서](phase2/20261127-p2-01/phase2_research_report.md) | SC-NEVPT2 기준의 물성 보정 및 후보 회수 |
| [Phase 2.5 보고서](phase2_5/20261127-p25-01/state_alignment_audit_report.md) | 공개 라벨, 가상 교환 및 로그 검증 참조판 |
| [상태 레코드 파서](blueoled/state_resolved/state_resolved_parser.py) | 에너지와 전이를 root로 결합하고 에너지 순위를 부여 |
| [공식 데이터와 체크섬](data/data_manifest.json) | Zenodo, Liverpool, PSDI 버전, 라이선스 및 다운로드 URL |

상태 파서의 유닛 테스트는 외부 데이터 없이 `python -m unittest discover -s tests/state_parser_tests -v`로 실행할 수 있다.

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
- [Term Paper 초고 v3](phase2_5/20261127-p25-01/term_paper_draft_v3.md)와 [PPT 설계 v1.4](phase2_5/20261127-p25-01/OLED_PPT_design_v1.4.md)

`python -m blueoled.literature`는 서지 확인과 유럽 PMC 공개 원문 확보를 재현한다. 원문 파일을 갖춘 다음 `python -m blueoled.core_review`로 열람 범위를 문헌 목록에 반영할 수 있다. [핵심 문헌 검토](research/literature/core_reading_notes.md)에 추가 원문과 보충자료 범위를 기록했다. 원본 CSV, 로컬 원문과 가상환경은 작업 폴더에 보관한다.

Liverpool의 다수 화학분자와 잠금 평가에서 사용한 양성 수는 서로 다른 분모다. SC-NEVPT2는 계산 참조로 사용했다. 제출용 결과의 범위는 고정 골격 분할과 수직 여기 물성에 한정된다.

## 데이터 출처와 재현 범위

원본 CSV와 대용량 ORCA·Gaussian 로그는 공식 저장소에서 받는다. 과거 매니페스트와 일부 문서 링크는 로컬 전용 증거를 가리킨다. 기존 연구 전체 테스트에는 원본과 로컬 증거가 필요하다. [Zenodo v1, CC BY 4.0](https://zenodo.org/records/19548907) · [Liverpool DataCat 1472, CC BY 3.0](https://datacat.liverpool.ac.uk/1472/) · [PSDI BenchmarkSet1500 v3](https://data-collections.psdi.ac.uk/api/records/ffxg4-z2e65)
