# 교차 기하 계산 입력

두 refcode의 TD-DFT 원래 계산은 Liverpool Gaussian 로그와 대응한다. 다중참조 계산은 PSDI에 공개된 B3LYP/6-31G* 최적화 기하와 대응한다. 이 폴더는 계산 교차를 위해 두 아카이브 좌표 각각에 Gaussian TD-DFT와 ORCA를 적용할 입력을 담는다. 각 입력에서 에너지와 상태를 대조할 현지 엔진이 확인되지 않아 교차 계산은 미실행이다.

| 기하 | Gaussian M06-2X/def2-SVP | ORCA SA-CASSCF(8,8), SC-NEVPT2/def2-TZVPP |
|---|---|---|
| Liverpool 아카이브 좌표 | 공개 로그로 원래 결과 확인 | 교차 입력 준비, 실행 BLOCKED |
| PSDI 최적화 XYZ | 교차 입력 준비, 실행 BLOCKED | 공개 로그로 원래 결과 확인 |

후속 실행은 아카이브 입력의 전하와 다중도, 기준 버전, 기저/ECP 처리와 수렴을 먼저 확인한다. ORCA의 대각 SC-NEVPT2와 QD-NEVPT2 출력은 별도 줄로 저장한다. 각 기하에서 원자가와 전이밀도를 이용해 상태 정체성을 대조하고, 같은 상태의 궤도 점유·NTO·전자와 정공 분포를 비교한다. 상태 정렬과 활성공간 검토가 끝난 계산에 SOC를 추가할 수 있다. [원래 로그 검증](../quantum_chemistry_evidence_manifest.json) · [좌표 대응](../candidate_geometry_comparison.csv)
