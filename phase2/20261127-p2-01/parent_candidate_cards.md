# Liverpool 부모 DB 후보 카드

세 refcode의 공식 Gaussian TD-DFT 로그를 Liverpool 아카이브에서 추출했다. 입력 좌표와 여기 에너지는 로그에서 확인했다. 아래 값은 동일 TD-DFT 프로토콜의 선별 결과이고, 해당 구조의 PSDI 참조 계산 또는 소자 성능과는 별개다. [Liverpool 공공 데이터](https://datacat.liverpool.ac.uk/1472/) · [로그 SHA-256](evidence/liverpool_log_inventory.json)

| ID와 분자식 | S₁ (eV) | ΔEₛₜ (eV) | f₁ | 문헌과 의미 |
|---|---:|---:|---:|---|
| GITWEO · C₁₉H₁₂N₄OS | 3.1708 | 0.1815 | 0.0957 | Qu 등의 1,2,3,4-thiatriazole 전자받개와 TADF 발광체 합성 논문에 연결된다. CSV 구조는 phenoxazine–aryl–thiatriazole로 해석된다. 논문의 개별 화합물 번호와 실험값은 refcode까지 대조한 뒤 연결한다. [출판 논문](https://pubmed.ncbi.nlm.nih.gov/30680814/) |
| MUKJOR · C₂₈H₁₇N₅ | 2.8955 | 0.1211 | 0.0533 | Liverpool 원행에는 구조 출판 DOI가 없다. CCDC 검색에서 CIF를 얻지 못했다. 2021년 별도 계산 연구의 SI에 같은 CCDC refcode가 나오지만, 이 SI는 구조의 최초 합성 출처를 확인해 주지 않는다. [계산 연구 SI](https://www.rsc.org/suppdata/d1/tc/d1tc00002k/d1tc00002k1.pdf) |
| VUYYIA · C₅₅H₃₄N₆O₃ | 2.8642 | 0.1978 | 0.0748 | Sk 등의 N-rich tridonor–acceptor 논문에 연결된다. CSV 구조에는 phenoxazine donor들이 있다. 계열 수준의 발광 근거와 refcode에 대응하는 실측값을 구분한다. [출판 논문](https://pubs.rsc.org/en/content/articlelanding/2020/tc/d0tc02520h) |

세 구조 모두 원래 Gaussian 로그가 정상 종료됐다. 후속 비교에서는 CCDC depositional identity, 원래 측정 조건과 결정 기하를 확인하고 동일 기하에서 고충실도 상태를 계산한다. MUKJOR의 원논문 연결 상태는 미확인이다. [구조 그림](candidate_structures.png) · [계산 상태와 진폭](candidate_td_dft_log_states.csv)
