"""Hand-written analysis rendered into iclr2027/report.html by report.py.
Every number is a {placeholder} filled from report.facts(): t_<topic>_<field> and a_<area>_lift come from
data/iclr2027/trends.json, m_<key>/c_<category> from the interest labels, nips_* from the committed NeurIPS
2026 data. A placeholder with no fact stops the build, so the text cannot drift from the numbers.
Strings are inserted as HTML."""

NOTES = [
    "<strong>리뷰어가 가장 후하게 본 쪽은 영상 생성·3D·체화(embodied)다.</strong> 고득점 대상 안의 비중을 심사 중 전체 안의 비중으로 나눈 값이 "
    "Video generation ×{t_video_generation_lift}(고득점 {t_video_generation_n_t}편), 3D Gaussian splatting ×{t_3d_gaussian_splatting_lift}, "
    "이해·생성 통합 멀티모달 ×{t_unified_multimodal_understanding_generation_lift}, World models ×{t_world_models_lift}, "
    "VLA·embodied ×{t_vision_language_action_vla_embodied_lift}다. 분야로 봐도 생성 모델(×{a_generative_models_lift}), "
    "비전·오디오 응용(×{a_applications_to_computer_lift}), 로보틱스(×{a_applications_to_robotics_lift}), 학습 이론(×{a_learning_theory_lift})이 1을 넘는다.",

    "<strong>에이전트는 가장 빠르게 늘었지만 점수는 박했다.</strong> 작년 심사 논문 대비 비중이 SWE·코딩 에이전트 ×{t_software_engineering_agents_growth}, "
    "에이전트 메모리 ×{t_agent_memory_growth}, 자기 진화 ×{t_self_evolving_self_improving_growth}, 도구 사용 ×{t_tool_use_function_calling_growth}로 늘었다. "
    "그런데 리뷰어 선호는 LLM 에이전트 전체 ×{t_llm_agents_agentic_lift}, 멀티에이전트 ×{t_multi_agent_systems_lift}, 도구 사용 ×{t_tool_use_function_calling_lift}, "
    "에이전트 안전 ×{t_agent_safety_guardrails_lift}로 모두 1보다 낮다. 제출이 몰린 만큼 눈에 띄는 기준이 올라간 것으로 보인다(추정).",

    "<strong>World model은 크게 늘었고 점수도 좋은 드문 주제다.</strong> 작년 대비 ×{t_world_models_growth}, 리뷰어 선호 ×{t_world_models_lift}"
    "(고득점 {t_world_models_n_t}편). VLA·embodied도 작년 대비 ×{t_vision_language_action_vla_embodied_growth}, 리뷰어 선호 ×{t_vision_language_action_vla_embodied_lift}로 같은 쪽에 있다.",

    "<strong>on-policy·self-distillation은 관심 분야 중 가장 큰 흐름이 됐다.</strong> 판독으로 고른 고득점 OPD·OPSD 논문이 {m_opsd}편으로 RAG({m_rag}편)보다 많다. "
    "NeurIPS 2026 정리에서는 채택 {nips_n}편 중 {nips_opsd}편이었다(채택 전체와 고득점 제출이라 기준은 다르다). 증류(distill) 키워드도 작년 대비 "
    "×{t_knowledge_distillation_growth}, 리뷰어 선호 ×{t_knowledge_distillation_lift}다. 연구는 '학생 롤아웃 전체에 교사 KL을 균일하게 거는' 레시피에서 "
    "어디서·어떤 (자기)교사에게 배울지 고르는 쪽으로 정교해지는 동시에, 다중 턴 에이전트·멀티모달·확산 생성으로 번지고 있다.",

    "<strong>RAG는 검색 에이전트와 장기 메모리로 옮겨갔고, 'RAG'라는 말의 점수는 낮다.</strong> RAG 키워드는 작년 대비 ×{t_rag_growth}, 리뷰어 선호 ×{t_rag_lift}로 "
    "둘 다 1보다 낮다. 판독한 고득점 RAG {m_rag}편에서 가장 큰 두 갈래는 단계별 신용할당으로 학습하는 검색 에이전트와, 원본을 보존하고 질의 시점에 증거를 조합하는 "
    "에이전트 장기 메모리다.",

    "<strong>의료 LLM은 작고 점수가 박하다.</strong> 의료 키워드의 리뷰어 선호는 ×{t_medical_clinical_lift}이고, 판독한 고득점 의료 LLM 논문은 {m_medical_llm}편이다"
    "(NeurIPS 2026 채택 정리에서는 {nips_med}편). 그 안의 중심은 근거를 스스로 모으고 검증하는 임상 에이전트, 근거·중간 추론이 확인되는 VLM 판독, 전문의 루브릭 평가이고, "
    "의료 RAG({c_medical_rag}편)와 의료 QA({c_medical_qa}편)는 드물다.",

    "<strong>'추론 모델'·'환각'이라는 말은 줄었다.</strong> 작년 대비 long CoT·reasoning model ×{t_reasoning_models_long_cot_growth}, 환각 ×{t_hallucination_growth}, "
    "test-time scaling ×{t_test_time_scaling_compute_growth}다. 'large language model'이라는 표현 자체도 크게 줄어서, 이 말들이 당연한 전제가 되어 초록에서 덜 쓰이는 "
    "영향이 섞여 있을 수 있다. test-time scaling은 비중이 줄었지만 남은 논문의 리뷰어 선호는 ×{t_test_time_scaling_compute_lift}다.",
]

NEXT_TOPICS = [
    dict(title="의료 근거를 특권 문맥으로 쓰는 on-policy self-distillation",
         why="OPSD의 큰 갈래 하나가 '특권 문맥 자기교사'(정답·지식·사용자 맥락을 본 자기 자신을 교사로)다. 고득점 의료 LLM {m_medical_llm}편 중 이를 의료에 쓴 논문은 "
             "몇 편뿐이다(MedRoAM·CEF-OPD 등). 가이드라인·EHR 원문·판독문을 특권 문맥으로 두면, 추론 때는 근거 없이도 근거에 맞는 답을 내도록 학습할 수 있다."),
    dict(title="단계별 보상으로 학습하는 의료 deep-search 에이전트",
         why="RAG에서 가장 큰 갈래가 단계별 신용할당·과정 보상으로 학습하는 검색 에이전트이고, 의료에서도 근거 획득을 순차 결정으로 보는 임상 에이전트가 늘었다(VAPA·CoSteP). "
             "그런데 의료 RAG로 판정된 고득점 논문은 {c_medical_rag}편이다. EHR·문헌 검색 단계마다 검증 가능한 보상을 주는 의료 검색 에이전트는 비어 있는 자리다."),
    dict(title="요약하지 않는 장기 기억 위의 임상 에이전트",
         why="RAG의 두 번째 큰 갈래가 '쓰기 시점에 요약하면 필요한 세부가 사라진다'는 문제의식에서 나온 장기 메모리(원본 보존 + 질의 시점 증거 조합)다. "
             "수년치 진료 기록을 다루는 EHR 에이전트에 그대로 맞는 설계인데, 의료 트리의 장기 기억·사례 검색 갈래는 아직 작다."),
    dict(title="정답이 아니라 근거와 과정을 채점하는 의료 평가",
         why="RAG와 의료 양쪽에서 '정답 정확도 대신 과정·증거를 측정하는 평가'가 막 시작됐다. 의료 VLM 판독에서 영역 근거·중간 추론 검증과 전문의 루브릭 보상이 떠오르는 만큼, "
             "인용한 근거의 정확성과 판독 과정을 함께 채점하는 벤치마크가 다음 단계다."),
]
