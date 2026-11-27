"""Render research documents directly from the final candidate and model artifacts."""

import json

import pandas as pd

from .acquisition import RUN, EARLIER


def load(name):
    return json.loads((RUN/f"{name}.json").read_text(encoding="utf-8"))


def write(name, content):
    (RUN/name).write_text(content.rstrip()+"\n",encoding="utf-8")


def main():
    versions = load("reference_version_manifest")
    archives = load("quantum_log_acquisition_manifest")
    available = [r for r in archives if r["status"]=="ACQUIRED"]
    completeness = sum(r.get("parser_status")=="PASS" for r in available)
    confidence = pd.read_csv(RUN/"reference_label_confidence.csv")
    crossed = int(((confidence.property=="f(S1)")&(confidence.v2_status=="VERIFIED_CORRECTED")).sum())
    prior_size = sum(r["origin"]=="prior_verified_archive" for r in available)
    raw_table = pd.read_csv(RUN/"candidate_verification_status.csv")
    status = versions["p0_states"]
    positives,negatives,unresolved = (status.get(key,0) for key in
        ("VERIFIED_CANDIDATE","VERIFIED_NONCANDIDATE","UNRESOLVED_PUBLISHED_CANDIDATE"))
    possible_gain = status.get("UNRESOLVED_POSSIBLE_GAIN",0)
    remaining = versions["V4"]["remaining"]
    bounds = "–".join(map(str,versions["strict_candidate_range_given_published_energy_gate"]))
    permutation = "–".join(map(str,versions["permutation_only_candidate_range_given_published_energy_gate"]))
    gains = int((~raw_table.v0_candidate & raw_table.v3_candidate.eq(True)).sum())
    losses = int((raw_table.v0_candidate & raw_table.v3_candidate.eq(False)).sum())
    candidate_scope = (f"공개 에너지 조건을 고정한 보수적 후보 수 범위는 {bounds}개다. "
                       f"미검증 행에서 공개 $f_1,f_2$의 대응만 바뀐다고 가정하면 {permutation}개다."
                       if remaining else
                       f"고정한 공개 에너지 조건에서 후보 **{positives}개**를 V4에 확정했다. "
                       f"V0에서 V4로 갱신하면서 {gains}개가 추가됐고 {losses}개가 제외됐다.")
    v4_link = " · [V4 후보](candidate_verified_v4.csv)" if remaining == 0 else ""
    v2 = versions["V2"]["candidates"]
    complete_p0 = versions["V3"]["direct_p0"]
    references = raw_table[raw_table.status.eq("VERIFIED_CANDIDATE")].id.tolist()
    control = pd.read_csv(RUN/"stratified_random_validation.csv")
    acquired_random = int(control.acquisition_status.eq("ACQUIRED").sum())
    verified_random = int(control.f1_confidence.str.startswith("VERIFIED").sum())
    corrected_random = int(control.f1_confidence.eq("VERIFIED_CORRECTED").sum())
    f_gate = load("oscillator_model_gate")
    engine = load("independent_reference_calculation_manifest")
    energy = pd.read_csv(RUN/"energy_model_metrics.csv")
    energy = energy[energy.fold.eq("all_oof")].pivot(index="model",columns="property",values="mae")
    energy_models = ("raw_td_dft","ols_joint_cg","catboost_joint_cg","extra_trees_independent_st",
                     "extra_trees_joint_cg","nested_energy_choice")
    energy_table = "\n".join(f"| {label} | {energy.at[label,'s1']:.3f} | {energy.at[label,'t1']:.3f} | {energy.at[label,'gap']:.3f} |"
                             for label in energy_models)
    uncertainty = pd.read_csv(RUN/"energy_model_paired_uncertainty.csv")
    gap_ols = uncertainty[(uncertainty.property=="gap")&(uncertainty.baseline=="ols_joint_cg")].iloc[0]
    scoring_ref = "V2" if remaining else "V4"
    budget = pd.read_csv(RUN/"budgeted_candidate_recovery.csv")
    budget = budget[(budget.cohort=="development")&(budget.fold=="pooled")&(budget.requested_budget==50)]
    budget_table = "\n".join(f"| {name} | {group.set_index('reference_version').at['V0','tp']:.2f} | "
        f"{group.set_index('reference_version').at[scoring_ref,'tp']:.2f} | {group.set_index('reference_version').at[scoring_ref,'fp']:.2f} |"
        for name,group in budget.groupby("strategy",sort=False))
    counts = budget.groupby("reference_version").reference_positives.first()
    v0_model = int(counts["V0"])
    current_positives = int(counts[scoring_ref])
    old_vs_new = {row.strategy:row.tp for row in budget[budget.reference_version.eq(scoring_ref)].itertuples()}
    raw_hits = int(old_vs_new["raw_tddft_distance"])
    hybrid_hits = int(old_vs_new["new_energy_with_fixed_ols_f_distance"])
    probability_hits = int(old_vs_new["new_energy_frequency_conditioned_on_fixed_f"])
    physical = pd.read_parquet(RUN/"state_resolved_transitions.parquet")
    physical = physical[physical.multiplicity.eq(1)&physical.oscillator_strength.notna()]
    relation_n = int(physical.oscillator_physical_match.sum())
    coverage = ("PASS" if remaining == 0 else "PARTIAL")
    completed_q = engine.get("pyscf_completed_pairs",[])
    if completed_q:
        pilot = pd.read_csv(RUN/"pyscf_geometry_comparison.csv")
        observations = ". ".join(
            (f"{row.id} ({row.method.split()[-1]}) ΔS₁={row.optimized_minus_xrd_s1_ev:+.4f} eV, Δf₁={row.optimized_minus_xrd_f1:+.4f}"
             + (f", ΔT₁={row.optimized_minus_xrd_t1_ev:+.4f} eV, 간격 변화={row.optimized_minus_xrd_gap_ev:+.4f} eV"
                if row.triplets_converged else ", 삼중항 비교 대기"))
            for row in pilot.itertuples())
        quantum = ("PySCF 2.15.1로 분자마다 결정 좌표와 최적화 좌표에 동일한 TD-DFT 설정을 적용했다. "
                   f"최적화–결정 차이는 다음과 같다. {observations}. "
                   "두 기하의 최저 에너지 순위를 비교했으며 파동함수나 NTO의 겹침은 미검증이다. "
                   "PBE 파일럿은 원래 Gaussian M06-2X 및 ORCA SC-NEVPT2와 별도 프로토콜이다. "
                   "[기하별 차이](pyscf_geometry_comparison.csv) · [PBE 원저](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.77.3865)")
    elif engine.get("pyscf_smoke_status")=="PASS":
        scf_count = len(engine["pyscf_scf_converged_geometry_jobs"])
        quantum = ("PySCF 2.15.1로 물의 M06-2X/def2-SVP SCF와 단일항·삼중항 TD-DFT 시험을 완료했다. "
                   f"분자 기하 {scf_count}개에서 바닥상태 SCF 수렴을 확인했다. "
                   "두 기하를 모두 완료한 분자의 들뜬상태 비교는 아직 없다. [시험 결과](pyscf_pilot/water.json)")
    else:
        quantum = "로컬에서 검증된 양자화학 실행 환경은 확인 대기다."
    cross_file = RUN/"pyscf_cross_protocol_comparison.csv"
    if cross_file.is_file():
        cross = pd.read_csv(cross_file)
        differences = ", ".join(f"{row.id} {'결정' if row.geometry=='xrd' else '최적화'} 좌표 {row.pyscf_minus_archive_s1_ev:+.3f} eV"
                                for row in cross.itertuples())
        quantum += (f"\n\n원본 로그와 원자 순서 및 좌표가 인쇄 정밀도에서 일치한 {len(cross)}개 기하에서 "
                    f"$S_1$의 PySCF–아카이브 차이를 계산했다. {differences}. 엔진과 계산 프로토콜이 함께 달라졌다. "
                    "[동일 좌표의 프로토콜 비교](pyscf_cross_protocol_comparison.csv)")
    qih_scf = sum(key.startswith("QIHFAQ") and key.endswith(".pbe-pilot")
                  for key in engine["pyscf_scf_converged_geometry_jobs"])
    if qih_scf and "QIHFAQ" not in engine["pyscf_full_singlet_triplet_pairs"]:
        quantum += (f"\n\nQIHFAQ의 기하 {qih_scf}개에서 PBE 바닥상태 SCF가 수렴했다. 단일항·삼중항을 모두 포함한 "
                    "기하 비교는 미완료다. [계산 상태](independent_reference_calculation_manifest.json)")
    if engine.get("pyscf_interrupted_geometry_jobs"):
        quantum += ("\n\nASIHOZ의 M06-2X 계산은 두 기하에서 SCF 수렴을 확인했으며, 약 6시간 후 TD-DFT 결과 없이 중단했다. "
                    "SCF 체크포인트는 로컬에 보관했다. "
                    "[계산 상태](independent_reference_calculation_manifest.json)")
    quantum_gate = "PARTIAL" if engine.get("pyscf_smoke_status")=="PASS" else "BLOCKED"
    root_method = "[저자 코드](https://github.com/OrganicAI-Lab/PSDI_Benchmark_Set_1500/blob/fb0ece43a3420306250f60330b0accab21cecc84/4_cclib.py)"
    paper = "[Zollner·Nematiaram 2026](https://strathprints.strath.ac.uk/97072/)"

    write("state_alignment_audit_report_v2.md", fr"""# BlueOLED-Design 상태 대응 감사와 에너지 모델

2026년 11월 27–28일 · 실행 `{RUN.name}` · 제출 기한 2026년 12월 10일

**공개 에너지 조건 123개 중 {complete_p0}개를 직접 판정했다.** 이 중 {positives}개는 후보, {negatives}개는 부적합이다. 직접 검증한 변경을 공개 라벨 위에 반영한 V2 후보 수는 {v2}개다. 개발 1,223개의 중첩 골격 평가에서 에너지 모델의 간격 MAE는 원본 0.405 eV에서 0.277 eV로 낮아졌다. {scoring_ref} 상위 50개에서 원본 거리 순위는 {raw_hits}개, 새 에너지와 고정 $f_1$ 거리 순위는 {hybrid_hits}개를 회수했다. [후보 상태](candidate_verification_status.csv) · [모델 지표](energy_model_metrics.csv)

## 1. 파서와 독립 재현

지정 커밋의 두 추출 함수를 기존 원본 19개에 직접 실행했다. 공개 에너지와 고정 root에서 읽은 $f$가 CSV 표시 정밀도에서 재현됐다. 새 스트리밍 파서는 SA-CASSCF, 대각 SC-NEVPT2, QD-NEVPT2와 Liverpool의 Gaussian TD-DFT 블록을 구분한다. ORCA의 에너지 행을 다중도·root와 초기 상태가 같은 전이 행에 연결한 뒤 상태 레코드 전체를 정렬했다. 원본 SHA-256, 상태 번호, root, 에너지 순위, 전이 ID, 쌍극자 벡터, 인쇄 줄을 보존했다. 기하·프로토콜 간 전자 상태 추적은 별도 문제다. {paper} · {root_method} · [재실행 결과](pinned_author_replay.csv) · [상태 Parquet](state_resolved_transitions.parquet)

이전 19개에서 13개의 교차와 QIBKER의 후보 판정이 재현됐다. QIBKER의 대각 root 2 전이는 $f_1=0.073378726$이고, 0.017 eV 간격 때문에 기본 간접 교환에는 포함되지 않았다. 전이 세기·전이 에너지·쌍극자 제곱이 있는 단일항 행 {len(physical):,}개 중 {relation_n:,}개가 인쇄 정밀도를 반영한 전기쌍극자 관계를 충족했다. `STATE`와 `ROOT`가 다른 경우, 준축퇴, 0 및 작은 $f$, 전이 누락, 비정상 종료, 방법 혼재와 상대 경로를 단위 테스트했다. [QIBKER 원본](https://data-collections.psdi.ac.uk/records/t9g3q-awv64) · [19개 독립 비교](phase25_independent_reproduction.csv) · [전공 메모](study_note_state_identity.md)

## 2. 직접 검증 범위와 참조판

공개 Zenodo와 PSDI의 동일한 계산 에너지를 대조했고, 3자리 에너지 수치에서 $0\le S_1-T_1\le0.20$ eV와 $2.7\le S_1\le3.2$ eV를 유리수로 평가했다. 공개 에너지 조건을 충족한 123개와 과거 후보가 P0에 포함된다. 어느 전이 세기가 대응하는지에 따라 $f_1\ge0.05$ 판정이 달라지는 사례를 먼저 확보했다. 원본 {len(available)}개 중 이전 증거 {prior_size}개를 재사용했고, 새 원본 {len(available)-prior_size}개를 공식 MD5와 크기로 확인했다. {completeness}개는 모든 대상 에너지와 전이 라벨을 직접 검증했다. 최저 단일항 전이를 상태 순위에 맞게 수정한 분자는 {crossed}개다. 이 건수는 표적 감사 범위에 한정된다. [P0 목록](candidate_energy_eligible_ids.csv) · [로그 매니페스트](quantum_log_acquisition_manifest.json)

| 판정 | 수 |
|---|---:|
| 로그 검증 후보 | {positives} |
| 로그 검증 부적합 | {negatives} |
| 미검증 공개 후보 | {unresolved} |
| 미검증이고 공개 $f_2$로 추가 가능 | {possible_gain} |
| 미검증이고 공개 $f_1,f_2$ 모두 0.05 미만 | {status.get('UNRESOLVED_BOTH_PUBLISHED_F_BELOW',0)} |

{candidate_scope} 확인한 후보는 {", ".join(references)}다. 에너지와 $f$의 검증 상태를 별도로 기록했다. V0는 공개 23개, V1은 가상 교환 24개, Phase 2.5 V2는 25개로 보존했다. 이 실행 V2는 {v2}개이고, V3는 로그로 검증한 물성만 포함한다. V4 상태는 `{versions['V4']['status']}`이며 V5는 전수 감사 대기다. [참조판 매니페스트](reference_version_manifest.json) · [물성별 신뢰도](reference_label_confidence.csv) · [후보 변동](candidate_membership_changes.csv){v4_link}

P1의 간접 정상군 10개를 $f_1$ 하한 기준 두 층에서 무작위 추출했다. 시드와 층별 모집단·선정확률을 다운로드 전에 기록했다. 표본에서 로그 {acquired_random}개를 확보해 $f_1$ {verified_random}개를 직접 확인했고 그중 {corrected_random}개는 상태 순위에 맞게 값을 변경했다. P1과 P2의 우선순위는 모집단 표에 보존했다. [층화 사전 추출](stratified_random_registration.csv) · [층화 검증](stratified_random_validation.csv) · [우선순위 모집단](audit_population.csv)

## 3. 에너지 모델과 후보 예산

기존 개발 1,223개와 외부 골격 폴드 5개를 고정하고 내부 3개 골격 폴드로 평균 MAE를 비교했다. 훈련 입력은 RDKit 설명자와 두 TD-DFT 에너지다. 독립 $S_1,T_1$ 및 공동 $C,G$를 평균 잔차, OLS, RF, ExtraTrees, CatBoost와 비교했다. 공동 모형은 $S_1=C+G/2$, $T_1=C-G/2$로 복원하며 $G$의 부호를 유지한다. 내부 선택은 CatBoost 공동 2개 폴드, ExtraTrees 공동 3개 폴드였다. 원본 전체 에너지 평가에는 공개 참조를 사용하고 로그를 확인한 범위를 별도로 표시했다. [모델 설정](energy_model_settings.json) · [중첩 선택](energy_model_inner_selection.csv)

| 모형 | $S_1$ MAE (eV) | $T_1$ MAE (eV) | $G$ MAE (eV) |
|---|---:|---:|---:|
{energy_table}

공동 중첩 모형과 공동 OLS의 간격 MAE 차이는 {gap_ols.delta_mae:+.4f} eV다. 고정 개발 OOF 오차를 골격 그룹으로 함께 재표집한 기술적 95% 구간은 [{gap_ols.lo_95:+.4f}, {gap_ols.hi_95:+.4f}] eV였다. [짝지은 오차 차이](energy_model_paired_uncertainty.csv)

동일한 개발 예측을 V0 양성 {v0_model}개와 {scoring_ref} 양성 {current_positives}개에 다시 채점했다. 거리, 임계값, 골격 다양성, 무작위, 내부 홀드 예측의 잔차 쌍을 사용한 에너지 통과 빈도를 비교했다. 통과 빈도는 기존 $f$ 예측을 고정한 조건에서 사용했다. 검증된 결합 $f$ 확률은 후속 단계다. 다음은 전체 개발 풀 $K=50$의 회수 수이며, $K=10,25,50,100$, 폴드별 예산 및 검증 공통 표본도 파일에 있다. [예산별 회수](budgeted_candidate_recovery.csv) · [임계값 비교](hard_threshold_candidate_recovery.csv) · [폴드별 척도](energy_rank_score_scale.csv)

| 선택 규칙 | V0 회수 | {scoring_ref} 회수 | {scoring_ref} 거짓 양성 |
|---|---:|---:|---:|
{budget_table}

## 4. 양자화학 실행 환경

{quantum}

ORCA·Gaussian 설치와 두 방법의 일치 검증은 미완료다. 사전 등록한 독립 외부 후보 15개는 기존 해시와 선정 이유를 보존했고 신규 고충실도 참조값은 아직 없다. [실행 매니페스트](independent_reference_calculation_manifest.json)

## 5. 게이트

| 게이트 | 상태 | 내용 |
|---|---|---|
| G0 보존 | PASS | Phase 1·2·2.5 로컬 해시 대조 |
| G1 새 상태 파서 | PASS | 상태 ID 결합, 에너지 순위, 누락 표시 |
| G2 기존 19개 | PASS | 고정 root 추출 및 기존 직접 결과 19/19 재현 |
| G3 에너지 조건 | PASS | 고정 공개 에너지 기준 123개 |
| G4 P0 원본 검증 | {coverage} | {complete_p0}/123 직접 판정 |
| G5 후보 판정 | PASS | 확인 사례와 조건부 후보 수 범위 산출 |
| G6 참조판 | PASS | V0–V3 분리 및 V4·V5 상태 |
| G7 에너지 모델 | PASS | 개발 1,223개 중첩 골격 평가 |
| G8 새 $f$ 모델 | BLOCKED | 개발에서 직접 확인 $f_1$ {f_gate["verified_f1_development"]}개, 0.05 근방 {f_gate["near_f1_0.05_in_development"]}개. 선택 편향과 영역 확인 필요 |
| G9 후보 예산 평가 | PARTIAL | 고정 $f$ 조합 평가 완료, 결합 $f$ 확률 보정 대기 |
| G10 독립 계산 | {quantum_gate} | 사전 등록 15개 보존, 실행 상태 `{engine['status']}`, 신규 고충실도 참조값 미확보 |
| G11 문서 | PASS | Term Paper v4, PPT v1.5 전체 16장 검토 |

기존 공개 358개는 새 모델 개발과 평가에서 제외했다. 강의 DB 인정 여부는 미확인이다. 원저 (>0.250)과 PSDI $>0.350$의 최초 모집 기준 차이는 실제 실행 근거가 필요하다. 원저자 문의 초안을 로컬에 갱신했다. [진동자 세기 학습 게이트](oscillator_model_gate.json) · [독립 계산 매니페스트](independent_reference_calculation_manifest.json) · [보존 증거](prior_integrity.json)

## 6. 연구 문서

- [Term Paper 초고 v4](term_paper_draft_v4.md) · [PPT 설계 v1.5](OLED_PPT_design_v1.5.md)
- [테스트 기록](validation.log) · [실행 해시](run_provenance.json)
""")
    write("term_paper_draft_v4.md", fr"""# 청색 TADF 계산 선별의 전자 상태 대응과 물리 일관 에너지 예측

BlueOLED-Design Term Paper 초고 v4 · 2026년 11월 28일 갱신 · 12월 10일 제출

## 초록

계산 기반 TADF 후보 판정에서 에너지와 진동자 세기의 원래 전자 상태를 연결하는 절차를 검증했다. 공식 ORCA 원본 19개와 고정 root 추출을 재현한 뒤 후보 관련 아카이브를 추가 감사했다. 공개 에너지 조건 123개 가운데 {complete_p0}개를 직접 판정해 후보 {positives}개와 부적합 {negatives}개를 확인했다. 개발 1,223개에서 에너지 중심과 부호 있는 간격을 공동으로 예측한 중첩 모형은 간격 MAE를 0.405 eV에서 0.277 eV로 낮췄다. 원본 TD-DFT 거리 순위는 {scoring_ref} 상위 50개에서 {raw_hits}개를 회수했고 새 에너지와 고정 진동자 세기를 결합한 거리 순위는 {hybrid_hits}개를 회수했다.

## 1. 문제와 배경

청색 TADF 계산 후보 탐색에서는 작은 단일항–삼중항 간격, 수직 $S_1$ 에너지, 진동자 세기를 함께 살핀다. 실제 발광과 RISC는 상태 성격, 환경 및 진동·스핀 결합도 고려해야 한다. Phase 1의 기존 358개 평가에서 간격 보정은 MAE를 0.386에서 0.282 eV로 낮췄고 세 물성 후보 두 개를 놓쳤다. Phase 2.5 독립 재분석은 전체 1,581개에서 311개의 명확한 교차 신호를 찾아, 전이 상태 라벨의 물리적 의미를 점검하는 계기가 됐다. {paper} · [이전 초고 v3](../../phase2_5/20261127-p25-01/term_paper_draft_v3.md) · [문헌 조사](../../research/literature/literature_matrix.csv)

## 2. 방법

Zenodo v1 및 PSDI v3에서 동일 CSD refcode와 영구 출처를 기록하고, 공개 3자리 기준 $0\le G\le0.20$ eV 및 $2.7\le S_1\le3.2$ eV를 유리수 비교로 적용했다. 전이 세기 경계는 $f_1\ge0.05$다. 모집 경계 $f_2-5f_1>0.250$과 $>0.350$의 기록 차이에 대한 초기 모집 스크립트와 난수 기록은 미확인이다. {paper} · [공개 Zenodo](https://zenodo.org/records/19548907) · [PSDI v3](https://data-collections.psdi.ac.uk/api/records/ffxg4-z2e65)

원저의 고정 root 추출 코드를 실행해 기존 19개를 재현하고, 상태 등록 파서로 에너지와 전이를 방법, 초기 상태, 다중도와 root에 맞춰 결합했다. 이 레코드를 에너지로 정렬한다. 인쇄값의 정밀도를 고려해 길이 게이지 $f=(2/3)E_\mathrm{{Ha}}|\mu|^2$ 관계를 검사했다. 확대 검증은 공식 MD5, 크기, SHA-256을 사용했다. 원본, 가상 교환, 검증 반영판 및 직접 검증값을 분리했다. {root_method} · [라벨 신뢰도](reference_label_confidence.csv) · [상태 레코드](state_resolved_transitions.parquet)

개발 1,223개의 이전 골격 외부 5-fold에 내부 3-fold를 적용했다. 설명자와 TD-DFT 에너지로 평균 잔차, OLS, RF, ExtraTrees, CatBoost를 비교했다. 독립 $S_1,T_1$과 $C=(S_1+T_1)/2, G=S_1-T_1$ 공동 회귀를 비교하며 $C,G$에서 예측 에너지를 복원했다. 신규 $f$ 모형 학습은 직접 확인 자료의 규모와 선택 편향 때문에 보류했다. 순위 실험에서는 기존 개발 예측의 $f$를 고정했다. [에너지 설정](energy_model_settings.json) · [학습 게이트](oscillator_model_gate.json)

## 3. 결과

기존 공식 ORCA 19개에서 13개 교차와 QIBKER 판정이 재현됐다. QIBKER에서 공개 $f_1=0.012313863$은 root 1에 대응했고 기하가 고정된 같은 대각 출력의 최저 단일항은 root 2이며 $f=0.073378726$이다. 대각 QIBKER $S_1$은 2.716 eV인 데 비해 별도 QD-NEVPT2 스펙트럼에서는 2.678 eV로 색 지표 아래였다. 같은 상태 정렬과 계산 프로토콜 선택 모두 선별 결과에 영향을 준다. [QIBKER 원본](https://data-collections.psdi.ac.uk/records/t9g3q-awv64) · [19개 재현](phase25_independent_reproduction.csv)

공개 에너지 조건 표본 {complete_p0}/123개에서 후보 {positives}개와 부적합 {negatives}개를 직접 확인했다. {candidate_scope} 공개 23개, 가상 교환 24개, 이전 보정판 25개, 이 실행에서 확인한 변경 반영판 {v2}개를 구분한다. [후보 변화](candidate_membership_changes.csv) · [참조판](reference_version_manifest.json){v4_link}

| 모형 | $S_1$ MAE (eV) | $T_1$ MAE (eV) | $G$ MAE (eV) |
|---|---:|---:|---:|
{energy_table}

중첩 선택은 전체 외부 폴드에서 공동 $C,G$를 선택했다. 개발 풀에서 $K=50$을 적용하면 {scoring_ref}의 참조 양성은 {current_positives}개다. 원본 거리 순위는 {raw_hits}개, 공동 에너지와 고정 $f$ 거리 순위는 {hybrid_hits}개, 기존 $f$에 조건부 에너지 통과 빈도를 적용한 순위는 {probability_hits}개를 회수했다. 이 비교의 평가 범위는 개발 표본이다. [예산 평가](budgeted_candidate_recovery.csv) · [전체 지표](energy_model_metrics.csv)

## 4. 한계와 결론

에너지를 보정하는 연구와 전이 상태를 검증하는 연구는 병행할 수 있다. 후보 회수에는 에너지와 전이 세기의 결합 오차가 함께 관여했다. 현재 자료는 후보 변화에 맞춰 원본을 우선 검증해 모집단 오류율 추정과 신규 $f$ 모델 평가에는 편향이 있다. 검증된 참조판을 확장하고 같은 기하의 전자 상태 대응을 확인한 뒤 $f$ 직접 회귀와 전이 쌍극자 기반 회귀를 비교한다. 기존 독립 15개는 계산 절차 파일럿이며, 강의 DB 인정 여부는 미확인이다. [연구보고서](state_alignment_audit_report_v2.md) · [독립 참조 등록](independent_reference_calculation_manifest.json) · [발표 설계 v1.5](OLED_PPT_design_v1.5.md)

{quantum}
""")
    old_ppt = (EARLIER/"OLED_PPT_design_v1.4.md").read_text(encoding="utf-8")
    # Preserve the 16-slide structure and revise only the evidence-bearing messages.
    table_lines = [line for line in old_ppt.splitlines() if line.startswith("| # ")
                   or line=="|---|---|---|---|---|" or line.split(" |",1)[0][2:].isdigit() and line.startswith("| ")]
    revised = {
        7: "고정 root를 읽는 저자 코드를 재실행했고 최초 모집 임계값의 차이를 기록했다.",
        8: "공개 에너지 게이트 123개를 정하고 양쪽 전이 세기를 기준으로 공식 로그를 우선 확보했다.",
        9: f"직접 후보 판정 {complete_p0}/123개와 공개·가상·검증 반영·직접 검증 참조판을 구분한다.",
        10: "개발 1,223개의 공동 C,G 중첩 모형이 간격 MAE를 0.405에서 0.277 eV로 낮췄다.",
        11: "간격 오차와 후보 회수를 분리하고 기존 f₁ 병목과 이어서 설명한다.",
        12: f"{scoring_ref} 상위 50개에서 원본 TD-DFT 거리 순위 {raw_hits}개와 새 에너지·고정 f₁ 거리 순위 {hybrid_hits}개를 비교한다.",
        13: "STATE, ROOT, 전이 ID를 먼저 대응시킨 뒤 에너지 순위와 길이 게이지 관계를 확인한다.",
        14: "기존 19개 로그에서 13개 교차를 재현하고, 가상 교환에서 빠진 QIBKER를 직접 확인했다.",
        15: (f"{', '.join(completed_q)}의 두 기하에서 같은 TD-DFT 설정을 사용한 파일럿의 한계를 제시한다."
             if completed_q else f"진동자 모델은 대표성 검증 대기이며 신규 {engine['pilot_n']}개는 독립 계산 파일럿으로 보존한다."),
        16: (f"확인된 후보 {positives}개와 미해결 {remaining}개를 제시하고, 현재 반영판 {v2}개의 범위를 설명한다."
             if remaining else f"공개 에너지 조건 123개를 전수 감사해 V4에 확정한 계산 후보 {positives}개를 제시한다."),
    }
    output = []
    for line in table_lines:
        cols = [cell.strip() for cell in line.strip("|").split("|")]
        if cols[0].isdigit() and int(cols[0]) in revised:
            cols[3] = revised[int(cols[0])]
            line = "| " + " | ".join(cols) + " |"
        output.append(line)
    if sum(line.split(" |",1)[0][2:].isdigit() for line in output)!=16:
        raise ValueError("Presentation lost a slide")
    write("OLED_PPT_design_v1.5.md",fr"""# BlueOLED-Design 발표 설계 v1.5

2026년 11월 28일 갱신 · 실행 `{RUN.name}` · 실제 슬라이드 제작 전

청색 TADF 선별의 물리적 기준을 도입하고, 간격 오차 감소와 후보 회수의 차이를 보여 준다. 에너지 순위와 전이 상태의 대응을 로그로 확인한 뒤, 후보 코호트의 검증 범위와 에너지 모델의 평가를 구분한다. Term Paper 제출과 추가 양자화학 및 소재 탐색은 별도로 관리한다. [v1.4](../../phase2_5/20261127-p25-01/OLED_PPT_design_v1.4.md)

## 16장 outline

{chr(10).join(output)}

## 검토와 대기 결정

1–6장은 과제 목표, 물리적 원리와 문제 범위를 이전 설계와 대조했다. 7–16장은 파서, 후보 감사, 에너지 모델, 후속 계산 근거를 갱신했다. 교수의 DB 인정 여부와 발표 시간은 확인 대기다. 12월 10일 Term Paper 제출 전 최소 범위는 후보 감사 및 검증된 에너지 실험이다.

| 날짜 | 버전 | 변경 | 주체 |
|---|---|---|---|
| 2026-11-27–28 | v1.5 | 스토리라인 및 7–16장 증거 갱신, 전체 16장 확인 | 연구 범위 사용자, 증거 정리 AI |

## 근거

- 7–9·13–14장 [재추출](phase25_independent_reproduction.csv) · [P0 후보 상태](candidate_verification_status.csv) · [참조판](reference_version_manifest.json)
- 10–12장 [에너지 비교](energy_model_metrics.csv) · [K 예산 비교](budgeted_candidate_recovery.csv)
- 15–16장 [Phase 3 실행 조건](oscillator_model_gate.json) · [독립 계산 준비](independent_reference_calculation_manifest.json) · [감사 보고서](state_alignment_audit_report_v2.md)
""")
    print("Updated audit report, Term Paper v4 and all 16 slides of PPT design v1.5.",flush=True)


if __name__=="__main__":
    main()
