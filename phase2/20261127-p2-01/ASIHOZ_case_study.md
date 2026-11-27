# ASIHOZ 사례

**검증 범위** · Liverpool과 Zenodo·PSDI의 동일 CCDC refcode, 연결 구조, 원래 Gaussian 로그 및 PSDI 최적화 좌표를 확인했다. 이 증거는 계산 입력으로 사용된 원자좌표를 보여 준다. 원래 실험 CIF와 결정 내 전체 배치는 별도로 확인해야 한다. [PSDI 계산 레코드](https://data-collections.psdi.ac.uk/api/records/saaj0-cnd35) · [구조 원논문](https://doi.org/10.1039/B308514G)

## 구조와 문헌

원논문은 주변 Se를 도입한 tetrathiafulvalene(TTF) 유도체 및 그 전하 전달 염의 결정과 전기 전도도를 조사했다. 원본 계산의 ASIHOZ는 C₁₇H₁₄O₂S₄Se₂로, 구조는 acetoxyphenyl과 methyl 치환기, 주변 ethylenediseleno 단위를 가진 TTF 골격이다. 원논문은 치환 TTF 계열의 Wittig형 축합과 전기화학·결정 분석을 보고한다. 논문에 함께 실린 TCNQ 공결정과 다른 유도체의 물성은 이 refcode에 연결하기 전까지 인용 범위에서 제외했다. 원논문에서 이 개별 구조의 OLED 또는 TADF 실증은 확인하지 못했다. [원논문](https://doi.org/10.1039/B308514G) · [CSV 기반 구조 그림](candidate_structures.png)

원논문 연결 항목 중 CCDC 216049의 등록 화합물명은 계산 구조에서 확인한 치환기와 일치한다. 216050에는 동일 donor와 TCNQ가 같이 기록된다. 이번 확보 자료에는 refcode와 216049를 직접 대조할 실험 CIF가 없어 216049는 가능한 대응으로만 기록했다. [CCDC 216049](https://api.datacite.org/dois/10.5517/cc77tbl) · [CCDC 216050](https://api.datacite.org/dois/10.5517/cc77tcm) · [CIF 접근 기록](evidence/phase2_cif_access.log)

## 실패의 계산적 이유

| 방법 | S₁ (eV) | S₂ (eV) | T₁ (eV) | T₂ (eV) | f₁ | f₂ | ΔEₛₜ (eV) |
|---|---:|---:|---:|---:|---:|---:|---:|
| TD-DFT | 3.2316 | 3.7021 | 2.9627 | 3.0056 | 0.001100 | 0.106800 | 0.2689 |
| SA-CASSCF | 4.607 | 5.477 | 3.702 | 4.059 | 0.100879 | 0.057583 | 0.905 |
| SC-NEVPT2 대각 에너지 | 2.973 | 3.389 | 2.804 | 3.328 | 0.065099 | 0.035628 | 0.169 |

TD-DFT의 세 기준이 모두 실패했다. Gaussian의 S₁은 상태 4이고 S₂는 상태 5다. S₁ 전이 쌍극자 성분은 (0.0712, −0.0957, −0.0069) a.u.였고, 가장 큰 인쇄 진폭은 132→134의 0.45186이었다. S₂의 주요 성분은 132→133의 0.55687이었다. 다중참조와의 직접 궤도 겹침은 이 숫자만으로 구할 수 없다. [상태표](candidate_state_comparison.csv) · [Gaussian 전이와 진폭](candidate_td_dft_log_states.csv)

ORCA에서 SA-CASSCF S₀→S₁과 CSV가 사용한 대각 SC-NEVPT2 스펙트럼의 전이 쌍극자 제곱은 둘 다 0.89385 a.u.²다. 이 두 스펙트럼 사이의 f₁ 감소는 같은 쌍극자에서 전이 에너지가 4.606560→2.972713 eV로 달라진 결과로 검산됐다. S₁의 SA-CASSCF 주 구성은 인쇄 가중치 0.86656인 `22210100`이다. 최저 삼중항의 SA-CASSCF root 번호는 0이고 대각 SC-NEVPT2 에너지에서 가장 낮은 것은 root 1이다. 이 순서 변경을 TD-DFT와 다중참조 사이의 싱글렛 상태 교환 증거로 확대할 수는 없다. [ORCA 에너지](candidate_orca_energies.csv) · [전이 강도 원천](candidate_oscillator_provenance.csv) · [활성공간 구성](candidate_casscf_ci_weights.csv)

## 기하와 확인이 남은 가설

감사한 SMILES의 연결성에 맞춰 25개 중원자를 대응하고, 대칭 매핑을 허용한 강체 정렬에서 RMSD **0.331 Å**를 얻었다. 비교한 결합 중 최대 길이 차이는 0.048 Å, 비틀림 각의 최대 차이는 37.14°였다. 이는 두 공개 계산의 기하가 다르다는 정량 근거다. 각 전자 상태의 같은 기하에서의 차이와 기하 변화의 독립 효과는 분리되지 않았다. 전자·정공 또는 NTO의 겹침으로 상태 성격을 비교할 후속 재계산 입력을 저장했다. [기하 요약](candidate_geometry_comparison.csv) · [결합·비틀림·평면성](candidate_geometry_items.csv) · [계산 입력](quantum_inputs/)
