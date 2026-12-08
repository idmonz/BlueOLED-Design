# BlueOLED-Design 최종 제출 패키지

## 제출 개정 v2.1

| 자료 | 파일 |
|---|---|
| 원고 | [Term Paper v2](BlueOLED_Term_Paper_Final_v2.md), 로컬 Word와 PDF |
| 발표 | [PowerPoint v2](BlueOLED_Presentation_Final_v2.pptx) · [PDF](BlueOLED_Presentation_Final_v2.pdf) · [설계 v1.8](OLED_PPT_design_v1.8.md) |
| 보충자료 | [PDF](supplementary_materials.pdf) · [문헌 45편 근거표](literature_evidence_matrix.csv) · [V4 전체 후보표](v4_candidate_table.csv) · [25개 구조 카드](v4_candidate_cards.md) |
| 연습 | [10분 대본](presentation_script_10min_v2.md) · [학습서](oral_exam_study_guide_v2.md) · [54문항](oral_exam_question_bank_v2.md) |
| 검증 | [최종 개정 감사](final_revision_audit.md) · [제출 상태](submission_readiness_v2.json) |

## 제출 안내와 이전 판

내부 완료 목표는 **2026년 12월 10일**, 공지상 공식 마감은 **2026년 12월 13일 일요일 23:59 KST**다. 제출은 학생에게 공유될 Drive 경로 또는 공지의 이메일 경로를 사용한다. 한국어 10분 영상과 10분 1:1 Zoom 구두시험 안내를 반영했다. 제출 및 예약은 별도다.

| 사용 목적 | 자료 |
|---|---|
| 최종 보고서 | [원고 Markdown](BlueOLED_Term_Paper_Final.md), 로컬 `BlueOLED_Term_Paper_Final.docx`와 `BlueOLED_Term_Paper_Final.pdf` |
| 발표 | [16장 PowerPoint](BlueOLED_Presentation_Final.pptx), 로컬 `BlueOLED_Presentation_Final.pdf`, [설계 v1.7](OLED_PPT_design_v1.7.md), [10분 대본](presentation_script_10min.md) |
| 구두시험 | [전공 학습서](oral_exam_study_guide.md), [54개 질문과 해설](oral_exam_question_bank.md) |
| 재현과 근거 | [최종 감사](final_research_audit.md), [문헌 45편](literature_evidence_matrix.csv), [V4 카드 25개](v4_candidate_cards.md), [통제 분석](controlled_property_ablation.csv) |
| 연구자 역할과 이후 작업 | [D01–D11](research_decision_summary.md), [후속 연구 로드맵](future_research_roadmap.md), [제출 상태](submission_readiness.json) |

Word·PDF 표지는 성명과 학번을 포함한 로컬 제출 파일이다. Word에서 제출일을 작성 후 PDF를 갱신한다. 영상은 이 패키지의 대본과 PPTX 노트를 활용해 실제 발화 시간을 측정하고 연구자가 녹화한다. 강의 자료와 녹음, 개인 제출 경로는 로컬 근거로 관리한다.

원본 자료가 있는 연구 저장소 루트에서 `python -m submission_final.reproduce_submission_analysis`를 실행하면 2×2 결과, 25개 후보 카드와 도식, 문헌 근거표와 데이터 그림을 재생성한다. 구조 DOI의 서지는 카드에 기록한 Crossref·출판사·PubMed 근거로 확인했다. 원본 계산·연구 결과는 고정 기준 커밋 f97306b, 연구자 채택 기록은 f31eb39에 있다.
