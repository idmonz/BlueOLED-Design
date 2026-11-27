# 유기 반도체 원본과 물성

| 출처 | 버전과 라이선스 | 확보 원본 | 연구에서의 역할 |
|---|---|---|---|
| [Zenodo](https://zenodo.org/records/19548907) | v1, CC BY 4.0 | Excited_states_energy.csv | TD-DFT, SA-CASSCF, SC-NEVPT2 짝 데이터 |
| [Liverpool DataCat](https://datacat.liverpool.ac.uk/1472/) | 1472, 메타데이터 개정 3, CC BY 3.0 | CSD_EES_DB.csv | 저충실도 TD-DFT 부모 데이터 |
| [PSDI](https://data-collections.psdi.ac.uk/api/records/ffxg4-z2e65) | v3, 2026-11-24, CC BY 4.0 | BenchmarkSet1500.csv | 다중참조 값 및 버전 감사 |

E(S₁)과 E(T₁)은 eV, f(S₁)은 무차원이다. ΔEₛₜ는 각 계산법 내에서 부호를 유지한다. 행은 CCDC 결정구조 관측치다. Connectivity ID는 중복 분자를 검출하는 분석용 그룹이다. 구조 오류와 교차 연결 모호성은 [감사 결과](../../results/data_audit.json)와 원본 행 번호로 추적한다.

Zenodo v1 및 PSDI v3의 관측치는 CCDC 기준으로 같은 1,581개였다. 공통 다중참조 열 12개는 설정한 허용 오차 내에서 일치했다. Liverpool과 Zenodo의 공통 TD-DFT 물성 6개도 일치했다. PSDI v3의 DOI 결측은 29행, Zenodo v1은 132행이었다. 저충실도 모집단과 참조 표본의 분포는 [비교표](../../results/parent_vs_paired_distribution.csv)를 참조한다. Zenodo와 PSDI는 한 벤치마크의 버전 교차 확인에 사용한다.
