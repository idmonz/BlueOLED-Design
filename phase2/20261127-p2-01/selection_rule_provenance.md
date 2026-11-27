# 표본 선정 규칙의 출처와 재계산

원저 Methods §2.1과 Fig. 2(출판 PDF 3쪽)는 A를 S₁−T₁ < 0.275 eV로, B를 S₂−S₁ < 0.250 eV와 f₂−5f₁ > 0.250의 동시 충족으로 설명한다. 본문은 추가 무작위 표본 186개를 보고한다. PSDI의 공개 버전 세 개는 B의 밝기 경계를 모두 >0.350으로 적었다. Zenodo v1 설명은 계산법과 열을 제시한다. 6월 저자 포스터의 모집 도식은 작은 간격과 이중여기 성격을 정성적으로 설명한다. 포스터의 별도 응용 선별에는 수치 기준이 있다. 초기 논문 원고와 원저 보충자료 파일은 확보하지 못했다. [출판본](https://strathprints.strath.ac.uk/97072/) · [PSDI 버전 API](https://data-collections.psdi.ac.uk/api/records/ffxg4-z2e65/versions) · [Zenodo v1](https://zenodo.org/records/19548907) · [저자 포스터](https://strathprints.strath.ac.uk/96412/)

| 모집단 | 분모 | >0.250 A∪B | >0.350 A∪B | 경계 변경으로 탈락 |
|---|---:|---:|---:|---:|
| Liverpool 원본 행 | 48,182 | 3,057 | 2,775 | 282 |
| Liverpool 정제 연결성 대표 | 47,327 | 2,999 | 2,719 | 280 |
| Zenodo 원본 및 연결성 대표 | 1,581 | 1,396 | 1,256 | 140 |

원본 CSV의 문자열을 Decimal로 읽어 엄격 부등호를 적용했다. 두 임계값 모두 A∩B는 세 모집단에서 0이었다. Zenodo에서 A∪B 바깥은 각각 185개와 325개다. 모든 표본이 A, B 또는 최종 데이터에 포함된 서로 다른 무작위 표본 186개로만 구성됐고 스냅샷도 동일하다고 가정하면, >0.250에서 그중 1개가 A∪B와 겹치는 경우와 양립한다. >0.350에서는 무작위 표본이 A∪B 밖에 모두 있더라도 최소 139개는 이 가정으로 설명되지 않는다. 실제 무작위로 고른 ID, 추출 순서 및 교집합은 확인되지 않았다. [재계산](selection_threshold_recount.csv) · [탈락 ID](selection_threshold_disagreement_ids.csv) · [경계값](selection_threshold_boundaries.csv)

저자 저장소의 공개 이력에서 Gaussian 입력 생성과 오류 복구, ORCA 계산 입력, cclib 결과 추출 및 예제 XYZ를 찾았다. 처음 1,581개를 선택한 코드와 무작위 시드, 중간 선정 목록, 실제 계산 수렴 제외 명단은 찾지 못했다. PMC의 출판 기록에서 보충파일 식별자를 확인했다. RSC, PMC 및 Europe PMC의 공개 경로에서 PDF 응답을 얻지 못했다. 두 임계값의 문서 표기와 공개 스냅샷 재계산을 확인했으며, 어떤 규칙이 최초 선정에 실행됐는지는 미확인으로 남긴다. [저자 저장소](https://github.com/OrganicAI-Lab/PSDI_Benchmark_Set_1500) · [PMC 원저](https://pmc.ncbi.nlm.nih.gov/articles/PMC13576401/) · [보충자료 접근 기록](evidence/publisher_si_access.log) · [파일 및 버전 증거](selection_source_versions.json)
