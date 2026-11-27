# 문헌과 데이터 표기 변경

| 확인 항목 | 이전 기록과 대조 결과 | 근거와 처리 |
|---|---|---|
| 10.1039/D6TA04292A | Zenodo 데이터 레코드에 적힌 이름은 “Multireference Excited-State Screening Reveals Hidden Candidate Space in Organic Semiconductors”다. 저널 출판본 제목은 “A multireference excited state database for correlation-aware screening of organic semiconductors in excitonic energy-materials discovery”다. | [출판본 기관 레코드](https://strathprints.strath.ac.uk/97072/)와 Crossref를 기준으로 논문 제목을 정정했다. 데이터 레코드 제목은 그대로 기록한다. |
| D6TA04292A의 표본 선정 | 출판본 Methods §2.1은 f₂−5f₁ > 0.250을, PSDI v3 메타데이터는 > 0.350을 기록한다. | [출판본](https://strathprints.strath.ac.uk/97072/)과 [PSDI v3 API 기록](../../data/source_metadata_psdi_v3.json)을 조회했다. 1,581개 파일의 일치 여부와 원래 선정 규칙의 차이는 서로 다른 검증 항목으로 보고한다. |
| Huang·Cole TADF 문헌 DB | SMILES가 있는 5,349개는 레코드 수이고, 그 하위 집합의 고유 구조는 1,318개로 보고됐다. 전체 25,482 레코드는 화합물 9,820개를 포함한다. | [출판본 Data Records](https://pmc.ncbi.nlm.nih.gov/articles/PMC10794197/). |
| 검색 후보 제외 | 후보 DOI 10.1103/physrevlett.123.233001 조회는 404였다. 10.1038/nphoton.2014.12는 이번 Crossref 시도에서 429였다. | [52개 조회 기록](crossref_verification.json). 미확인 항목은 이번 45편에서 제외했다. HTTP 429는 접근 상태로 기록한다. |

마스터 프롬프트에 열거한 19개 논문 DOI를 Crossref에서 각각 확인했다. 원문에 근거한 사항은 [핵심 논문 열람 기록](core_reading_notes.md)에 저장했다. DOI 접근 상태와 연구 내용의 직접 확인 범위는 [문헌 목록](literature_matrix.csv)에서 확인할 수 있다.
