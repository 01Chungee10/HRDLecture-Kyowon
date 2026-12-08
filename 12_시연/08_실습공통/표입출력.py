"""한글 표 항목을 읽고 쓰는 경계. 계산식과 모델의 내부 키는 유지합니다."""
import csv as _hrd_csv

_HRD_LABELS = {'1': '주제1구성비', '2': '주제2구성비', '3': '주제3구성비', '4': '주제4구성비', 'K': '주제수', 'abs_smd': '절대표준화평균차이', 'adjusted_estimate': '보정추정값', 'aggregation_rule': '집계기준', 'analysis_role': '분석용도', 'as_of': '기준일', 'assigned': '교육배정여부', 'assignment_cutoff': '교육배정기준점', 'assumed_untreated_differential_change': '교육없이발생할변화차이가정', 'attended': '교육참석여부', 'author_intended_reading_not_gold_label': '작성자가의도한해석(정답아님)', 'bandwidth': '기준점주변분석범위', 'baseline_date': '사전기준일', 'behavior_score_post': '사후행동점수', 'behavior_score_pre': '사전행동점수', 'business_context': '사업맥락', 'candidate_id': '후보과제번호', 'ci95_high': '95%신뢰구간상한', 'ci95_low': '95%신뢰구간하한', 'ci_high': '신뢰구간상한', 'ci_low': '신뢰구간하한', 'clarity_1to5': '설명명확성(1~5점)', 'cluster': '군집', 'comment': '주관식의견', 'comparison_id': '비교번호', 'completed': '수료여부', 'content_level': '분석단위', 'control_change': '비교집단변화', 'control_id': '비교대상번호', 'control_mean': '비교집단평균', 'control_mean_post': '비교집단사후평균', 'control_mean_pre': '비교집단사전평균', 'control_post': '비교대상사후값', 'control_pre': '비교대상사전값', 'control_ps': '비교대상성향점수', 'control_team': '비교대상팀', 'converged': '수렴여부', 'course_end': '과정종료일', 'course_id': '과정번호', 'course_start': '과정시작일', 'covariate_measured_at': '사전변수측정시점', 'current_skill_1to5': '현재역량(1~5점)', 'data_access_1to5': '자료접근성(1~5점)', 'data_readiness': '자료준비도', 'data_readiness_1to5': '자료준비도(1~5점)', 'definition': '정의', 'denominator': '분모', 'did': '변화차이', 'document_id': '문서번호', 'documents_at_or_above_threshold': '기준이상문서수', 'domain': '영역', 'draft_label': '검토초안분류', 'em_iterations': '모형추정반복횟수', 'emotion_anticipation_score': '기대정서점수', 'emotion_anxiety_worry_score': '불안걱정정서점수', 'emotion_complaint_score': '불평정서점수', 'emotion_label': '정서명', 'emotion_no_emotion_score': '정서없음점수', 'estimate': '추정값', 'estimated_jump': '기준점에서의차이', 'exclusivity_mean': '주제구분도평균', 'external_score_observed': '타인평가관측여부', 'feasibility': '실행가능성', 'feasibility_1to5': '실행가능성(1~5점)', 'feedback_at': '피드백시점', 'final_error_rate_percent': '최종오류율(%)', 'final_error_reports': '최종오류보고서건수', 'flag_abs_smd_gt_point1': '집단간차이점검필요(0.1초과)', 'flag_definition': '점검표시기준', 'flagged_documents': '점검대상문서수', 'followup_date': '후속점검일', 'frex_words': '빈도와고유성기준대표어', 'from_wave': '비교시작시점', 'hours_attended': '참석시간', 'human_review_required': '사람의검토필요', 'importance_1to5': '중요도(1~5점)', 'in_common_support': '공통비교범위포함', 'inference': '추론방법', 'interpretation': '해석', 'interview_id': '면담번호', 'invitation_date': '안내일', 'invited': '교육안내대상여부', 'is_synthetic': '실습용가상자료여부', 'item': '문항', 'job_scope': '담당업무', 'kote_labels_at_0.4': '기준0.4이상정서명', 'kote_scores_at_0.4': '기준0.4이상정서점수', 'label': '항목명', 'label_status': '분류상태', 'leader_id': '팀장번호', 'leader_tenure_years': '팀장경력(년)', 'logit': '로그오즈값', 'logit_distance': '로그오즈거리', 'main_barrier': '주요장애요인', 'manager_support_1to5': '상사지원(1~5점)', 'matched': '매칭여부', 'mean': '평균', 'mean_1to5': '평균(1~5점)', 'mean_change_control': '비교집단평균변화', 'mean_change_treated': '참여집단평균변화', 'mean_proportion': '평균비중', 'meaning': '의미', 'measurement_time': '측정시기', 'median_1to5': '중앙값(1~5점)', 'minutes_per_report': '보고서당소요시간(분)', 'missing': '결측여부', 'missing_reason': '결측사유', 'n': '표본수', 'n_complete_pairs': '완전관측쌍수', 'n_control': '비교집단수', 'n_excluded_pairs': '제외쌍수', 'n_item_missing': '문항결측수', 'n_leaders_or_teams': '팀장또는팀수', 'n_left': '기준점미만표본수', 'n_matched_pairs': '매칭쌍수', 'n_missing': '결측수', 'n_positive_4or5': '긍정응답수(4~5점)', 'n_responses': '응답건수', 'n_right': '기준점이상표본수', 'n_score_1': '1점응답수', 'n_score_2': '2점응답수', 'n_score_3': '3점응답수', 'n_score_4': '4점응답수', 'n_score_5': '5점응답수', 'n_treated': '참여집단수', 'n_unit_clusters': '조직단위집락수', 'n_valid': '유효응답수', 'n_valid_manager': '상사유효평가수', 'n_valid_peer': '동료유효평가수', 'n_valid_report': '부하유효평가수', 'n_valid_self': '본인유효평가수', 'need_gap': '요구격차', 'need_score': '교육필요도점수', 'negative_cues': '어려움표현', 'nontraining_requirement': '교육외필요조건', 'nontraining_support': '교육외지원', 'o1_100': '목표1점수(100점)', 'o2_100': '목표2점수(100점)', 'o3_100': '목표3점수(100점)', 'o4_100': '목표4점수(100점)', 'observed': '관측값', 'observed_date': '관측일', 'observed_problem': '확인한문제', 'outcome': '결과지표', 'p_value': '유의확률', 'pace_1to5': '진행속도적절성(1~5점)', 'pair_id': '매칭쌍번호', 'participated': '교육참여여부', 'period_days': '측정기간(일)', 'person_id': '대상자번호', 'planned': '계획값', 'positive_cues': '도움표현', 'positive_percent_valid': '유효응답중긍정비율(%)', 'positive_wilson95_high': '긍정비율95%구간상한', 'positive_wilson95_low': '긍정비율95%구간하한', 'practice_1to5': '실습유용성(1~5점)', 'pre_ax_score': '사전인공지능활용점수', 'pre_minutes_per_report': '사전보고서당소요시간(분)', 'pre_variable': '사전변수', 'preferred_learning_support': '선호하는학습지원', 'prior_ai_experience': '사전인공지능사용경험', 'prior_ai_experience_pre': '교육전인공지능사용경험', 'prior_ai_hours': '사전인공지능학습시간', 'priority': '우선순위', 'probability_words': '확률기준대표어', 'process_standard_1to5': '업무절차표준화(1~5점)', 'profile': '프로파일', 'propensity': '성향점수', 'q01': '문항01점수', 'q02': '문항02점수', 'q03': '문항03점수', 'q04': '문항04점수', 'q05': '문항05점수', 'q06': '문항06점수', 'q07': '문항07점수', 'q08': '문항08점수', 'quote': '인용문', 'rater_changed_from_pre2': '직전사전평가이후평가자변경', 'rater_id': '평가자번호', 'rater_replacement_forms': '평가자변경평가지수', 'rater_role': '평가자관계', 'rater_type': '평가자유형', 'regex_observed_in_text': '원문에서확인할표현', 'relevance_1to5': '업무관련성(1~5점)', 'report_count': '보고서건수', 'reports_per_hour': '시간당보고서건수', 'request_date': '요청일', 'request_id': '요청번호', 'requester_role': '요청자역할', 'respondent_id': '응답자번호', 'response_id': '응답번호', 'rework_hours_included': '포함된재작업시간', 'role_pre': '교육전직무', 'same_text_n': '같은문장응답수', 'sample': '표본구분', 'scenario_id': '사례번호', 'score_external_100': '타인평가점수(100점)', 'score_manager_100': '상사평가점수(100점)', 'score_peer_100': '동료평가점수(100점)', 'score_report_100': '부하평가점수(100점)', 'score_self_100': '본인평가점수(100점)', 'sd': '표준편차', 'sd_1to5': '표준편차(1~5점)', 'se': '표준오차', 'se_hc3': '이분산보정표준오차', 'semantic_coherence_mean': '주제내일관성평균', 'sessions_attended': '참석차시수', 'shifted_ci95_high': '가정보정95%구간상한', 'shifted_ci95_low': '가정보정95%구간하한', 'smd': '표준화평균차이', 'source_type': '자료유형', 'speaker_role': '발언자역할', 'status': '처리상태', 'submitted': '제출여부', 'submitted_date': '제출일', 't_df': '티분포자유도', 'task_hours_monthly': '월간업무시간', 'task_name': '업무명', 'team_id': '팀번호', 'team_name': '팀명', 'team_size': '팀인원', 'tenure_years_pre': '교육전근속기간(년)', 'term': '모형항목', 'text': '원문', 'theme_candidates': '주제검토후보', 'theta': '문서별주제비중', 'threshold': '판정기준', 'to_wave': '비교종료시점', 'token': '추출어', 'tokens': '추출어목록', 'top_words': '상위단어', 'topic': '주제번호', 'topic_1_proportion': '주제1비중', 'topic_2_proportion': '주제2비중', 'topic_3_proportion': '주제3비중', 'topic_4_proportion': '주제4비중', 'topic_hint': '주제참고분류', 'total_hours': '총업무시간', 'training_request': '교육요청', 'transfer_plan_1to5': '현업적용계획(1~5점)', 'treated_change': '참여대상변화', 'treated_id': '참여대상번호', 'treated_mean': '참여집단평균', 'treated_mean_post': '참여집단사후평균', 'treated_mean_pre': '참여집단사전평균', 'treated_post': '참여대상사후값', 'treated_pre': '참여대상사전값', 'treated_ps': '참여대상성향점수', 'treated_team': '참여대상팀', 'type': '유형', 'uncertainty_scope': '불확실성범위', 'unit': '단위', 'unit_id': '조직단위번호', 'unmatched_reason': '매칭되지않은이유', 'use_and_limit': '활용과한계', 'variable': '변수명', 'wave_id': '측정시점', '': '원문행번호'}
_HRD_INTERNAL = {label: key for key, label in _HRD_LABELS.items()}

def _hrd_internal(name):
    return _HRD_INTERNAL.get(name, name)

def _hrd_label(name):
    return _HRD_LABELS.get(str(name), name)

def _hrd_normalized_columns(columns):
    names = [_hrd_internal(name) for name in columns]
    if len(names) != len(set(names)):
        raise ValueError("같은 항목의 한글명과 영문명이 중복되어 있습니다.")
    return names

def _hrd_dict_reader(*args, **kwargs):
    reader = _hrd_csv.DictReader(*args, **kwargs)
    reader.fieldnames = _hrd_normalized_columns(reader.fieldnames or [])
    return reader

class _hrd_dict_writer(_hrd_csv.DictWriter):
    def __init__(self, f, fieldnames, *args, **kwargs):
        super().__init__(f, [_hrd_label(k) for k in fieldnames], *args, **kwargs)

    def _dict_to_list(self, rowdict):
        return super()._dict_to_list({_hrd_label(k): v for k, v in rowdict.items()})

class _hrd_writer:
    """이 과정의 CSV는 첫 행이 항목명입니다. 이후 자료 행은 그대로 씁니다."""
    def __init__(self, *args, **kwargs):
        self.writer = _hrd_csv.writer(*args, **kwargs)
        self.first_row = True

    def writerow(self, row):
        if self.first_row:
            row = [_hrd_label(name) for name in row]
            self.first_row = False
        return self.writer.writerow(row)

    def writerows(self, rows):
        for row in rows:
            self.writerow(row)

def _hrd_read_csv(*args, **kwargs):
    import pandas as pd
    frame = pd.read_csv(*args, **kwargs)
    frame.columns = _hrd_normalized_columns(frame.columns)
    return frame

def _hrd_to_csv(frame, *args, **kwargs):
    return frame.rename(columns=_hrd_label).to_csv(*args, **kwargs)
