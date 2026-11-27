# 전공 메모 · 에너지 순위와 전자 상태 ID

ORCA 표의 `STATE`는 출력 위치이고 `ROOT`는 해당 다중도 안의 계산 상태 식별자다. 에너지 순위 $S_1,S_2$는 각 계산 프로토콜에서 별도로 정한다. 감사한 대각 NEVPT2 출력에서는 보정으로 두 root의 순서가 바뀌어도 전이 쌍극자를 같은 root에 연결한다. 전이 ID로 에너지와 진동자 세기를 결합한 뒤 레코드 전체를 정렬한다. [검증 사례](phase25_independent_reproduction.csv) · [ORCA NEVPT2 매뉴얼](https://orca-manual.mpi-muelheim.mpg.de/contents/modelchemistries/NEVPT2.html)

길이 게이지에서 $f=(2/3)\Delta E_{\mathrm{Ha}}|\boldsymbol{\mu}|^2$이다. 여기 에너지 $\Delta E$가 eV로 주어지면 27.211386245988 eV/하트리로 나눈다. 인쇄된 에너지, 쌍극자 제곱, $f$에는 각각 반올림 오차가 있다. $f=0$도 유효한 관측이다. 출력에 전이 ID가 누락되면 해당 상태의 진동자 세기는 미확인이다. [파서](../../blueoled/state_resolved/state_resolved_parser.py)

QD 방법에는 준축퇴 상태 혼합이 포함된다. 서로 다른 계산의 동일 순위와 같은 상태 번호만으로 물리적 상태를 동일시하기 어렵다. 상태 특성은 파동함수 겹침, CI 성분 또는 NTO 등으로 별도로 확인한다. 이번 검증은 아카이브 내부의 수치 대응 감사이며 다른 기하에서의 상태 추적은 후속 계산 문제다. [원저](https://strathprints.strath.ac.uk/97072/) · [ORCA 매뉴얼](https://orca-manual.mpi-muelheim.mpg.de/contents/modelchemistries/NEVPT2.html)

AI가 원본 로그와 문헌을 바탕으로 작성한 메모다. 연구자의 원문 확인 여부는 아직 기록되지 않았다.
