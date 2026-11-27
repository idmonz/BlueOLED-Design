# QIHFAQ 사례

**검증 범위** · CCDC refcode과 CSV 연결 구조를 Liverpool과 PSDI 계산 로그에 연결했다. 구조 출판원은 알카인의 금속 없는 입체특이적 bis-silylation 연구다. 원논문의 CIF에 여러 화합물이 포함되며, 개별 CCDC deposition 번호나 논문 내 화합물 번호는 독립 대조가 필요한 항목이다. [구조 원논문](https://pubs.acs.org/doi/abs/10.1021/om3009958) · [PSDI 계산 레코드](https://data-collections.psdi.ac.uk/api/records/9vxfv-36t78)

## 구조와 문헌

CSV의 QIHFAQ 구조는 C₃₄H₅₂ClN₃Si₂이며 carbene 유래 N-헤테로고리, Si–Cl 중심, phenyl·trimethylsilyl 치환 알켄을 포함한다. 원논문은 NHC가 지지하는 silylaminosilylene이 cis-1,2-bis-silylated alkene 계열을 주는 반응을 조사했다. 이 계열의 합성·구조 근거 확인과 해당 결정의 OLED/TADF 검증은 다른 항목이다. 개별 refcode의 광물리·소자 결과는 확인하지 못했다. [원논문](https://pubs.acs.org/doi/abs/10.1021/om3009958) · [CSV 기반 구조 그림](candidate_structures.png)

DataCite의 원논문 관련 CCDC 항목은 pyridyl·ester·diphenyl 치환 등 다른 생성물과 전구체도 포함한다. CCDC 885920 메타데이터에는 diphenylphosphino 생성물이 명시되어 QIHFAQ의 연결 구조와 다르다. 원 논문의 공개 기록에서 확인한 반응 계열을 근거로 특정 화합물 번호나 입체화학을 부여하지 않았다. [관련 결정 기록](evidence/qih_related.json) · [885920 등록 정보](https://api.datacite.org/dois/10.5517/ccyqw2l) · [CIF 접근 기록](evidence/phase2_cif_access.log)

## 실패의 계산적 이유

| 방법 | S₁ (eV) | S₂ (eV) | T₁ (eV) | T₂ (eV) | f₁ | f₂ | ΔEₛₜ (eV) |
|---|---:|---:|---:|---:|---:|---:|---:|
| TD-DFT | 3.5182 | 3.6226 | 3.3473 | 3.4943 | 0.003500 | 0.015600 | 0.1709 |
| SA-CASSCF | 4.227 | 5.457 | 4.026 | 4.426 | 0.099155 | 0.061736 | 0.201 |
| SC-NEVPT2 대각 에너지 | 3.185 | 4.731 | 3.137 | 4.150 | 0.074711 | 0.053528 | 0.048 |

TD-DFT 간격은 원래 범위에 들었다. 수직 S₁과 f₁에서 실패해 간격 보정만으로 회수할 수 없었다. Gaussian의 S₁과 S₂는 각각 상태 3과 4다. 보관된 ORCA 출력에서 SA-CASSCF와 대각 SC-NEVPT2의 S₁·S₂ 전이 쌍극자 성분은 같고 전이 에너지가 바뀐다. 감사를 통해 f 변화가 같은 쌍극자에서 에너지 비율로 설명되는 두 스펙트럼을 구분했다. 이 비교로 TD-DFT와 다중참조 사이의 전하이동·국소상태 배정을 확정할 수는 없다. [방법별 상태표](candidate_state_comparison.csv) · [Gaussian 전이와 진폭](candidate_td_dft_log_states.csv) · [ORCA 전이 강도 원천](candidate_oscillator_provenance.csv)

Gaussian S₁의 전이 쌍극자 크기는 0.20095 au이고, 가장 큰 출력 진폭은 161→163의 0.53002다. ORCA의 SA-CASSCF와 대각 SC-NEVPT2 S₁ 제곱값은 모두 0.95736 au²다. QD-NEVPT2 S₁은 0.87956 au²와 f₁=0.068644526을 기록했다. SA-CASSCF와 대각 SC의 최저 triplet은 모두 root 0이며 T₂는 root 1에서 root 2로 달라졌다. 상태 대응이 없는 서로 다른 기하의 궤도 번호로 상태 정체성을 판단하지 않았다. [ORCA 전이 모멘트](candidate_orca_dipoles.csv) · [상태 순서](candidate_orca_energies.csv) · [활성공간 CI](candidate_casscf_ci_weights.csv)

## 기하와 확인이 남은 가설

40개 중원자를 감사한 연결성으로 대응한 RMSD는 **0.293 Å**다. 최대 결합 길이 차이는 0.088 Å였고 최대 비틀림 차이는 12.95°였다. 이 기하 차이와 전자구조 방법 차이의 기여를 나누려면 같은 상태를 두 기하에서 추적해야 한다. 계산 기준에 가까운 S₁ 값의 민감도, 활성공간 상태 추적, 중성 분자의 환경 효과를 후속 계산으로 확인한다. [기하 비교](candidate_geometry_comparison.csv) · [계산 입력](quantum_inputs/)
