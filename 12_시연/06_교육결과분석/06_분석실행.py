#!/usr/bin/env python3
"""Reproduce the NEW AX case from six flat CSV attachments, offline.
No model downloads, API calls, installation, or reading generator parameters.
"""

# HRD_KOREAN_TABLE_IO_BEGIN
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

# HRD_KOREAN_TABLE_IO_END

from pathlib import Path
import argparse, datetime, hashlib, json, math, platform, time
import numpy as np
import pandas as pd
from scipy.special import expit
from scipy import stats
import scipy
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

COURSE="과정01"
SCENARIO="자료01"
FILES=["01_교육참여.csv","02_교육후_설문.csv","03_다면평가.csv",
       "04_행동점수_패널.csv","05_팀업무지표_패널.csv","06_사전명부_분석용.csv"]
COVARS=["pre_ax_score","leader_tenure_years","team_size","data_access_1to5",
        "process_standard_1to5","manager_support_1to5","prior_ai_hours","pre_minutes_per_report"]
ITEMS=[f"q{i:02d}" for i in range(1,9)]
RITEMS=["relevance_1to5","practice_1to5","clarity_1to5","pace_1to5","transfer_plan_1to5"]
RLABELS=["업무 관련성","실습의 도움","설명의 명확성","진행 속도","적용 계획"]

def native(obj):
    if isinstance(obj,dict):return {str(k):native(v) for k,v in obj.items()}
    if isinstance(obj,(list,tuple)):return [native(v) for v in obj]
    if isinstance(obj,np.ndarray):return native(obj.tolist())
    if isinstance(obj,np.integer):return int(obj)
    if isinstance(obj,np.floating):return None if not np.isfinite(obj) else float(obj)
    if isinstance(obj,float) and not math.isfinite(obj):return None
    if isinstance(obj,np.bool_):return bool(obj)
    return obj
def dump(path,value):
    path.write_text(json.dumps(native(value),ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")
def save(path,df):
    _hrd_to_csv(df, path,index=False,encoding="utf-8-sig",float_format="%.10f",na_rep="")
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def records(df):return native(df.to_dict("records"))

def linear_fit(y,x,clusters):
    y=np.asarray(y,float);x=np.asarray(x,float);clusters=np.asarray(clusters)
    n,k=x.shape; unique=np.unique(clusters);g=len(unique)
    if n<=k or g<3 or np.linalg.matrix_rank(x)!=k:
        raise ValueError("Not enough independent observations/clusters, or singular model.")
    beta=np.linalg.lstsq(x,y,rcond=None)[0]
    residual=y-x@beta; bread=np.linalg.inv(x.T@x)
    # CR1 sandwich, including finite-sample correction and t(G-1) interval.
    meat=np.zeros((k,k))
    for group in unique:
        idx=clusters==group;s=x[idx].T@residual[idx];meat+=np.outer(s,s)
    cov=(g/(g-1))*((n-1)/(n-k))*bread@meat@bread
    se=np.sqrt(np.maximum(np.diag(cov),0));q=stats.t.ppf(.975,g-1)
    return dict(beta=beta,se=se,low=beta-q*se,high=beta+q*se,
                p=2*stats.t.sf(np.abs(beta/np.maximum(se,1e-15)),g-1),
                n=n,clusters=g,df=g-1,
                normal_equation_max_error=float(np.max(np.abs(x.T@residual))),
                inference="operating-unit cluster CR1; t(G-1); conditional on analysis sample/model")
def mean_cluster(values,units):
    fit=linear_fit(values,np.ones((len(values),1)),units)
    return dict(estimate=fit["beta"][0],se=fit["se"][0],ci95_low=fit["low"][0],ci95_high=fit["high"][0],
                p_value=fit["p"][0],n=fit["n"],n_unit_clusters=fit["clusters"],t_df=fit["df"],
                inference=fit["inference"])

def reaction_analysis(reaction,attendance,out):
    eligible=set(attendance.loc[attendance.attended==1,"leader_id"])
    assert reaction.leader_id.is_unique and set(reaction.leader_id)<=eligible
    rows=[]
    for item,label in zip(RITEMS,RLABELS):
        x=pd.to_numeric(reaction[item],errors="raise").dropna()
        assert x.between(1,5).all() and (x%1==0).all()
        n=len(x);positive=int((x>=4).sum());p=positive/n
        z=stats.norm.ppf(.975);den=1+z*z/n;centre=(p+z*z/(2*n))/den;half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
        rows.append(dict(item=item,label=label,n_responses=len(reaction),n_valid=n,n_item_missing=len(reaction)-n,
          mean_1to5=x.mean(),median_1to5=x.median(),sd_1to5=x.std(ddof=1),
          n_positive_4or5=positive,positive_percent_valid=100*p,
          positive_wilson95_low=100*(centre-half),positive_wilson95_high=100*(centre+half),
          **{f"n_score_{k}":int((x==k).sum()) for k in range(1,6)}))
    table=pd.DataFrame(rows);save(out/"03_반응_문항별집계.csv",table)
    positive=["도움","좋았","기대","분명","유용","쉬워"]
    negative=["부족","어려","걱정","어렵","빠르","필요"]
    themes={"자료·권한":["자료","권한"],"검토·근거":["검토","근거","오류","대조"],
            "학습 속도":["화면","단계","기초","연습","설명"],"현업 실험":["시간","일정","월말","실험","적용"],
            "성과 측정":["효과","시간","오류율","기준"]}
    textrows=[]
    for _,r in reaction.iterrows():
        txt="" if pd.isna(r["comment"]) else str(r["comment"]).strip()
        pos=[w for w in positive if w in txt];neg=[w for w in negative if w in txt]
        uncertain=any(w in txt for w in ["모르","아직","비교할 자료"])
        label="missing" if not txt else "mixed" if pos and neg else "positive" if pos else "negative" if neg else "uncertain" if uncertain else "neutral"
        textrows.append(dict(response_id=r.response_id,leader_id=r.leader_id,comment=txt,
            draft_label=label,positive_cues="|".join(pos),negative_cues="|".join(neg),
            theme_candidates="|".join(k for k,v in themes.items() if any(w in txt for w in v)),
            human_review_required=1,label_status="lexical draft; not KOTE, not ground truth"))
    texts=pd.DataFrame(textrows);save(out/"04_반응_원문검토초안.csv",texts)
    groups=[]
    for status,g in attendance[attendance.attended==1].groupby("status"):
        nr=int(reaction.leader_id.isin(g.leader_id).sum())
        groups.append(dict(status=status,eligible=len(g),respondents=nr,nonrespondents=len(g)-nr))
    return dict(eligible_attendees=len(eligible),responses=len(reaction),nonresponses=len(eligible)-len(reaction),
        response_rate_percent=len(reaction)/len(eligible)*100,nonempty_comments=int((texts.comment!="").sum()),
        items=records(table),response_groups=groups,draft_sentiment_counts=texts.draft_label.value_counts().to_dict(),
        theme_counts={theme:int(texts.theme_candidates.str.contains(theme,regex=False).sum()) for theme in themes},
        interpretation="72 respondents only; item missingness excluded itemwise. Satisfaction/plans are not behavior or productivity effects. Lexical labels require reading every original comment.",
        intervals="Wilson intervals are illustrative conditional uncertainty; voluntary response bias is not removed.",
        results={"items":"03_반응_문항별집계.csv","texts":"04_반응_원문검토초안.csv"})

def score_check(raw,panel):
    # Independent scoring path: per-form Python arithmetic then per-role aggregation.
    values={}
    for r in raw.to_dict("records"):
        valid=[float(r[x]) for x in ITEMS if pd.notna(r[x])]
        if len(valid)<6:continue
        key=(r["leader_id"],r["wave_id"])
        values.setdefault(key,{}).setdefault(r["rater_role"],[]).append((sum(valid)/len(valid)-1)*25)
    maxerr=0.;nmiss=0
    for r in panel.to_dict("records"):
        d=values.get((r["leader_id"],r["wave_id"]),{})
        valid=len(d.get("manager",[]))>=1 and len(d.get("peer",[]))>=1 and len(d.get("report",[]))>=2
        expected=.25*np.mean(d["manager"])+.25*np.mean(d["peer"])+.5*np.mean(d["report"]) if valid else np.nan
        observed=r["score_external_100"]
        if pd.isna(expected):assert pd.isna(observed);nmiss+=1
        else:
            assert pd.notna(observed)
            maxerr=max(maxerr,abs(expected-observed))
    assert maxerr<1e-7
    return dict(raw_forms=len(raw),panel_rows_verified=len(panel),external_missing_rows=nmiss,
                maximum_abs_score_difference=maxerr,self_excluded=True)

def design(roster):
    numeric=roster[COVARS].astype(float)
    if numeric.isna().any().any():raise ValueError("Pre-covariate missing; do not silently impute.")
    scaled=(numeric-numeric.mean())/numeric.std(ddof=0)
    dummies=pd.get_dummies(roster.business_context,prefix="context",drop_first=True,dtype=float)
    x=np.column_stack([np.ones(len(roster)),scaled,dummies])
    names=["intercept",*COVARS,*dummies.columns]
    balance=pd.concat([numeric,dummies],axis=1)
    return x,names,balance

def fit_ps(x,y):
    b=np.zeros(x.shape[1]);last=-np.inf
    for iteration in range(1,101):
        p=expit(x@b);weight=np.maximum(p*(1-p),1e-10)
        score=x.T@(y-p);hessian=x.T@(x*weight[:,None])
        delta=np.linalg.solve(hessian,score)
        ll=float(np.sum(y*(x@b)-np.logaddexp(0,x@b)))
        step=1.
        while step>1e-8:
            candidate=b+step*delta
            trial=float(np.sum(y*(x@candidate)-np.logaddexp(0,x@candidate)))
            if trial>=ll-1e-10:break
            step*=.5
        b=candidate
        if np.max(np.abs(step*delta))<1e-9:break
    else:raise ValueError("Propensity model did not converge.")
    p=expit(x@b)
    if np.min(p)<1e-8 or np.max(p)>1-1e-8:raise ValueError("Quasi separation; analysis needs redesign.")
    return p,x@b,dict(iterations=iteration,max_abs_score=float(np.max(np.abs(x.T@(y-p)))),coefficients=b.tolist())

def matching(d):
    treated=d[d.attended==1];control=d[d.attended==0]
    low=max(treated.logit.min(),control.logit.min());high=min(treated.logit.max(),control.logit.max())
    pooled=math.sqrt(((len(treated)-1)*treated.logit.var(ddof=1)+(len(control)-1)*control.logit.var(ddof=1))/(len(d)-2))
    caliper=.2*pooled
    d=d.copy();d["in_common_support"]=d.logit.between(low,high).astype(int)
    remaining=set(d.loc[(d.attended==0)&(d.in_common_support==1),"leader_id"])
    pairs=[]
    for t in d[(d.attended==1)&(d.in_common_support==1)].sort_values(["logit","leader_id"],ascending=[False,True]).itertuples():
        pool=d[(d.leader_id.isin(remaining))&(d.unit_id==t.unit_id)].copy()
        pool["distance"]=(pool.logit-t.logit).abs()
        pool=pool[pool.distance<=caliper+1e-12].sort_values(["distance","leader_id"])
        if pool.empty:continue
        c=pool.iloc[0];remaining.remove(c.leader_id)
        pairs.append(dict(pair_id=f"AX_M{len(pairs)+1:03d}",unit_id=t.unit_id,
          treated_id=t.leader_id,control_id=c.leader_id,treated_team=t.team_id,control_team=c.team_id,
          treated_ps=t.propensity,control_ps=c.propensity,logit_distance=float(c.distance)))
    pairdf=pd.DataFrame(pairs)
    matched=set(pairdf.treated_id)|set(pairdf.control_id)
    d["matched"]=d.leader_id.isin(matched).astype(int)
    d["unmatched_reason"]=["" if row.matched else "outside_common_support" if not row.in_common_support else
                           "no_available_same_unit_control_within_caliper" if row.attended else "control_not_selected" for row in d.itertuples()]
    return d,pairdf,dict(caliper_multiplier=.2,pooled_logit_sd=pooled,caliper_logit=caliper,
         common_support_logit=[low,high],n_treated_support=int(d.query("attended==1").in_common_support.sum()),
         n_control_support=int(d.query("attended==0").in_common_support.sum()),
         n_pairs=len(pairdf),matching="descending treated logit; exact unit; nearest within caliper; 1:1 no replacement; deterministic ID tie-break")

def paired_values(panel,pairs,outcome,from_wave,to_wave,allowed_pairs=None):
    idcol="leader_id"
    wide=panel.pivot(index=idcol,columns="wave_id",values=outcome)
    rows=[]
    for p in pairs.itertuples():
        ids=[p.treated_id,p.control_id]
        vals=wide.loc[ids,[from_wave,to_wave]].to_numpy()
        complete=np.isfinite(vals).all() and (allowed_pairs is None or p.pair_id in allowed_pairs)
        if complete:
            rows.append(dict(pair_id=p.pair_id,unit_id=p.unit_id,
              treated_pre=vals[0,0],treated_post=vals[0,1],control_pre=vals[1,0],control_post=vals[1,1],
              treated_change=vals[0,1]-vals[0,0],control_change=vals[1,1]-vals[1,0],
              did=(vals[0,1]-vals[0,0])-(vals[1,1]-vals[1,0])))
    return pd.DataFrame(rows)

def did_result(panel,pairs,outcome,fromwave,towave,comparison,allowed=None):
    d=paired_values(panel,pairs,outcome,fromwave,towave,allowed)
    ci=mean_cluster(d.did,d.unit_id)
    return {**ci,"comparison_id":comparison,"outcome":outcome,"from_wave":fromwave,"to_wave":towave,
       "n_matched_pairs":len(pairs),"n_complete_pairs":len(d),"n_excluded_pairs":len(pairs)-len(d),
       "n_leaders_or_teams":2*len(d),"treated_mean_pre":d.treated_pre.mean(),"treated_mean_post":d.treated_post.mean(),
       "control_mean_pre":d.control_pre.mean(),"control_mean_post":d.control_post.mean(),
       "mean_change_treated":d.treated_change.mean(),"mean_change_control":d.control_change.mean(),
       "uncertainty_scope":"conditional on fitted PS, fixed matching, endpoint-complete pairs; not PS or match-selection uncertainty"},d

def balance_table(d,balance,pairs,complete_ids,productivity_ids):
    indexed=balance.set_index(d.leader_id)
    full_t=d.loc[d.attended==1,"leader_id"];full_c=d.loc[d.attended==0,"leader_id"]
    samples={"before":(full_t,full_c),"matched":(pairs.treated_id,pairs.control_id)}
    cp=pairs[pairs.pair_id.isin(complete_ids)]
    samples["behavior_complete"]=(cp.treated_id,cp.control_id)
    pp=pairs[pairs.pair_id.isin(productivity_ids)]
    samples["productivity_complete"]=(pp.treated_id,pp.control_id)
    rows=[]
    for variable in balance.columns:
        denominator=np.sqrt((indexed.loc[full_t,variable].var(ddof=1)+indexed.loc[full_c,variable].var(ddof=1))/2)
        for label,(tids,cids) in samples.items():
            mt=indexed.loc[tids,variable].mean();mc=indexed.loc[cids,variable].mean()
            smd=(mt-mc)/denominator if denominator>0 else 0.
            rows.append(dict(sample=label,variable=variable,n_treated=len(tids),n_control=len(cids),
               treated_mean=mt,control_mean=mc,smd=smd,abs_smd=abs(smd),flag_abs_smd_gt_point1=abs(smd)>.1,
               denominator="original full-sample pooled SD, fixed across stages"))
    return pd.DataFrame(rows)

def quant_analysis(roster,attendance,raw,panel,prod,out):
    assert len(roster)==240 and roster.leader_id.is_unique and roster.team_id.is_unique
    assert len(attendance)==240 and attendance.leader_id.is_unique
    assert set(roster.leader_id)==set(attendance.leader_id)==set(panel.leader_id)==set(prod.leader_id)
    assert not panel.duplicated(["leader_id","wave_id"]).any()
    assert not prod.duplicated(["team_id","wave_id"]).any()
    assert set(panel.wave_id)==set(prod.wave_id)=={"PRE1","PRE2","POST1","FOLLOWUP"}
    assert roster.baseline_date.eq("2027-07-27").all()
    assert sum(attendance.attended)==90 and sum(attendance.invited)==96
    expected=panel[panel.wave_id=="PRE2"].set_index("leader_id").score_external_100
    np.testing.assert_allclose(roster.set_index("leader_id").pre_ax_score.sort_index(),expected.sort_index(),atol=1e-7)
    preprod=prod[prod.wave_id=="PRE2"].set_index("leader_id").minutes_per_report
    np.testing.assert_allclose(roster.set_index("leader_id").pre_minutes_per_report.sort_index(),preprod.sort_index(),atol=1e-7)
    checks=score_check(raw,panel)
    # Matching is fully decided from pre covariates + actual attendance; no outcome is an input.
    d=roster.merge(attendance[["leader_id","attended"]],on="leader_id",validate="one_to_one")
    x,names,balance=design(d);p,logit,psfit=fit_ps(x,d.attended.to_numpy())
    d["propensity"]=p;d["logit"]=logit
    d,pairs,matchinfo=matching(d)
    assert pairs.treated_id.is_unique and pairs.control_id.is_unique
    assert set(pairs.treated_id).isdisjoint(set(pairs.control_id))
    assert pairs.logit_distance.max()<=matchinfo["caliper_logit"]+1e-12
    save(out/"05_성향점수와선택상태.csv",d)
    save(out/"06_고정매칭쌍.csv",pairs)
    primary,bpairs=did_result(panel,pairs,"score_external_100","PRE2","FOLLOWUP","behavior_primary")
    productivity,ppairs=did_result(prod,pairs,"minutes_per_report","PRE2","FOLLOWUP","productivity_primary")
    bpost,_=did_result(panel,pairs,"score_external_100","PRE2","POST1","behavior_post1_secondary")
    ppost,_=did_result(prod,pairs,"minutes_per_report","PRE2","POST1","productivity_post1_secondary")
    bpre,_=did_result(panel,pairs,"score_external_100","PRE1","PRE2","behavior_prepath",set(bpairs.pair_id))
    ppre,_=did_result(prod,pairs,"minutes_per_report","PRE1","PRE2","productivity_prepath",set(ppairs.pair_id))
    quality,_=did_result(prod,pairs,"final_error_rate_percent","PRE2","FOLLOWUP","quality_secondary",set(ppairs.pair_id))
    throughput,_=did_result(prod,pairs,"reports_per_hour","PRE2","FOLLOWUP","throughput_secondary",set(ppairs.pair_id))
    selfdid,_=did_result(panel,pairs,"score_self_100","PRE2","FOLLOWUP","self_descriptive")
    # Illustrative differential trend sensitivity in the outcome's natural unit.
    trend_sensitivity=[]
    for result,deltas in [(primary,[-2.,0.,2.]),(productivity,[-5.,0.,5.])]:
        for bias in deltas:
            trend_sensitivity.append(dict(comparison_id=result["comparison_id"],
                assumed_untreated_differential_change=bias,adjusted_estimate=result["estimate"]-bias,
                shifted_ci95_low=result["ci95_low"]-bias,shifted_ci95_high=result["ci95_high"]-bias,
                interpretation="illustrative fixed-bias scenario; not estimated bias and not a robust causal interval"))
    comparisons=[primary,productivity,bpost,ppost,bpre,ppre,quality,throughput,selfdid]
    save(out/"08_질문별_변화차이.csv",pd.DataFrame(comparisons))
    save(out/"15_가정민감도.csv",pd.DataFrame(trend_sensitivity))
    save(out/"16_행동_완전관측쌍.csv",bpairs);save(out/"17_생산성_완전관측쌍.csv",ppairs)
    bal=balance_table(d,balance,pairs,set(bpairs.pair_id),set(ppairs.pair_id));save(out/"07_공변량균형.csv",bal)
    # Adjusted follow-up association; everyone with observed outcome, before matching.
    follow=panel[panel.wave_id=="FOLLOWUP"][["leader_id","score_external_100"]]
    reg=d.merge(follow,on="leader_id",validate="one_to_one").dropna(subset=["score_external_100"])
    ids=reg.index.to_numpy()
    xr=np.column_stack([np.ones(len(reg)),reg.attended.to_numpy(),x[ids,1:]])
    rfit=linear_fit(reg.score_external_100,xr,reg.unit_id)
    regnames=["intercept","attended",*names[1:]]
    coeff=pd.DataFrame(dict(term=regnames,estimate=rfit["beta"],se=rfit["se"],ci95_low=rfit["low"],ci95_high=rfit["high"],p_value=rfit["p"]))
    save(out/"09_회귀계수.csv",coeff)
    regression=dict(estimate=rfit["beta"][1],se=rfit["se"][1],ci95_low=rfit["low"][1],ci95_high=rfit["high"][1],
       n=rfit["n"],n_attended=int(reg.attended.sum()),n_nonattended=int((reg.attended==0).sum()),
       n_unit_clusters=rfit["clusters"],n_excluded=240-rfit["n"],controls=names[1:],
       inference=rfit["inference"],meaning="adjusted follow-up association, not automatically causal",
       normal_equation_max_error=rfit["normal_equation_max_error"])
    matched_post={**mean_cluster(bpairs.treated_post-bpairs.control_post,bpairs.unit_id),
       "n_complete_pairs":len(bpairs),"meaning":"same complete pairs as behavior DID; cross-sectional difference"}
    matched_baseline=mean_cluster(bpairs.treated_pre-bpairs.control_pre,bpairs.unit_id)
    attrition=[]
    for domain,frame,col in [("behavior",panel,"score_external_100"),("productivity",prod,"minutes_per_report")]:
        for wave,g in frame.groupby("wave_id"):
            merged=g.merge(attendance[["leader_id","attended"]],on="leader_id",validate="one_to_one")
            for attended,sub in merged.groupby("attended"):
                attrition.append(dict(domain=domain,wave_id=wave,attended=int(attended),planned=len(sub),
                    observed=int(sub[col].notna().sum()),missing=int(sub[col].isna().sum())))
    save(out/"10_표본과결측.csv",pd.DataFrame(attrition))
    descriptives=[]
    panel_att=panel.merge(attendance[["leader_id","attended"]],on="leader_id",validate="many_to_one")
    for (wave,att),group in panel_att.groupby(["wave_id","attended"]):
        for variable in ["score_external_100","score_self_100","score_manager_100","score_peer_100","score_report_100","o1_100","o2_100","o3_100","o4_100"]:
            vals=group[variable].dropna()
            descriptives.append(dict(wave_id=wave,attended=int(att),variable=variable,n_valid=len(vals),n_missing=len(group)-len(vals),mean=vals.mean(),sd=vals.std(ddof=1)))
    save(out/"18_다면과목표별_기술통계.csv",pd.DataFrame(descriptives))
    dump(out/"11_원자료재채점검증.json",checks)
    # Arithmetic verification of DID using group means; independent from pair-level subtraction.
    check_did=(bpairs.treated_post.mean()-bpairs.treated_pre.mean())-(bpairs.control_post.mean()-bpairs.control_pre.mean())
    assert abs(check_did-primary["estimate"])<1e-10
    # Exact same-unit matching: verify against the authoritative roster.
    unitmap=roster.set_index("leader_id").unit_id
    assert all(unitmap[t]==unitmap[c]==u for t,c,u in zip(pairs.treated_id,pairs.control_id,pairs.unit_id))
    checks.update(dict(joins_unique=True,all_attendees_in_roster=True,matching_has_no_outcome_covariates=True,
        same_unit_pairs=True,no_reused_controls=True,all_distances_within_caliper=True,
        pre_covariate_names=COVARS,independent_did_arithmetic_error=abs(check_did-primary["estimate"]),
        covariance_score_residual=psfit["max_abs_score"]))
    dump(out/"13_독립검증.json",checks)
    def flags(sample):
        b=bal[bal["sample"]==sample]
        return dict(max_abs_smd=b.abs_smd.max(),flagged_variables=b.loc[b.flag_abs_smd_gt_point1,"variable"].tolist())
    # All planned unit-waves remain in raw files; absence is not a zero score.
    return dict(population={"leaders":240,"teams":240,"unit_clusters":24,"invited":96,"attended":90,"nonattended":150},
        multirater={"planned_forms":len(raw),"leader_waves":len(panel),
            "aggregation":"manager25% + peer25% + reports50%; valid form >=6/8 items; >=1 manager,1 peer,2 reports",
            "self":"separate descriptive score; excluded from external score","checks":checks},
        psm={**matchinfo,"fit":psfit,"fit_coefficient_names":names,
             "balance_before":flags("before"),"balance_matched":flags("matched"),"balance_behavior_complete":flags("behavior_complete"),
             "balance_productivity_complete":flags("productivity_complete"),
             "n_matched_units":int(pairs.unit_id.nunique()),
             "n_treated_unmatched":90-len(pairs),"n_control_unmatched":150-len(pairs),
             "matching_recomputed_from_scratch":True,"fixed_provided_matching_reused":False},
        regression=regression,matched_post=matched_post,matched_baseline=matched_baseline,
        behavior=primary,productivity=productivity,quality=quality,throughput=throughput,
        prepath={"behavior":bpre,"productivity":ppre,
            "interpretation":"Two pre waves give only one pre interval. Non-significance does not establish parallel trends; unequal calendar gaps are not annualized."},
        comparisons=comparisons,trend_sensitivity=trend_sensitivity,attrition=attrition,
        limitations=["All input observations are newly simulated, not evidence of a real intervention.",
          "Attendance is nonrandom. Unmeasured motivation/support, concurrent changes and spillovers may remain.",
          "Exact-unit matching plus common support/caliper limits the target population; report lost pairs.",
          "Check both matched and outcome-complete balance; abs SMD >0.1 is a warning threshold, not proof of bias or validity.",
          "Complete-case attrition can select the sample. No imputation or inverse missingness weighting was performed.",
          "Intervals condition on fitted scores/matching and do not include match-selection uncertainty.",
          "Two primary outcomes and multiple secondary comparisons are unadjusted; treat this as a teaching analysis, not confirmatory evidence.",
          "Monthly workload complexity can differ even when report definitions match.",
          "Reduced minutes indicate capacity, not payroll savings. No actual monetary return is calculated.",
          "Matched time improvement with a quality CI crossing zero does not prove quality noninferiority."])

def plots(summary,out):
    candidates=["/System/Library/Fonts/AppleSDGothicNeo.ttc","/System/Library/Fonts/Supplemental/AppleGothic.ttf"]
    if platform.system()=="Windows":
        # Matplotlib can otherwise fall back to DejaVu Sans, which lacks Hangul.
        for family in ("Malgun Gothic","Noto Sans CJK KR","NanumGothic"):
            try:
                candidates.insert(0,font_manager.findfont(family,fallback_to_default=False))
                break
            except ValueError:
                continue
    for path in candidates:
        if Path(path).exists():
            font_manager.fontManager.addfont(path)
            plt.rcParams["font.family"]=font_manager.FontProperties(fname=path).get_name();break
    plt.rcParams.update({"axes.spines.top":False,"axes.spines.right":False,"axes.unicode_minus":False,
        "font.size":11,"figure.facecolor":"white","axes.facecolor":"white","svg.fonttype":"path","svg.hashsalt":"ax2027-v1"})
    orange="#E86B25";gray="#8B939B"
    def export(fig,stem):
        fig.savefig(out/(stem+".svg"),bbox_inches="tight",metadata={"Date":None})
        fig.savefig(out/(stem+".png"),dpi=170,bbox_inches="tight");plt.close(fig)
    if "reaction" in summary:
        rows=summary["reaction"]["items"];fig,ax=plt.subplots(figsize=(9,4.2))
        means=[r["mean_1to5"] for r in rows]
        ax.barh([r["label"] for r in rows],means,color=orange,height=.55)
        for j,(m,r) in enumerate(zip(means,rows)):ax.text(m+.06,j,f'{m:.2f} / 5  (유효 n={r["n_valid"]})',va="center")
        ax.set_xlim(0,5.3);ax.invert_yaxis();ax.set_xlabel("5점 척도 평균 · 문항별 결측 제외")
        ax.set_title("실습용 설문 응답 72명",loc="left",pad=16)
        export(fig,"20_반응")
    if "behavior" in summary:
        bal=_hrd_read_csv(out/"07_공변량균형.csv");vars_=list(bal.variable.unique());fig,ax=plt.subplots(figsize=(9,5.8))
        for sample,c,label in [("before",gray,"매칭 전"),("matched",orange,"매칭 후"),("behavior_complete","#313A44","행동 완전관측")]:
            x=bal[bal["sample"]==sample].set_index("variable").loc[vars_]
            ax.scatter(x.abs_smd,np.arange(len(vars_)),c=c,label=label,s=38)
        ax.axvline(.1,color="#444",linestyle="--",linewidth=1)
        labels={"pre_ax_score":"사전 행동점수","leader_tenure_years":"리더 경력","team_size":"팀 규모","data_access_1to5":"자료 접근","process_standard_1to5":"업무 표준화","manager_support_1to5":"관리자 지원","prior_ai_hours":"사전 AI 학습시간","pre_minutes_per_report":"사전 분/보고건","context_사업관리":"업무 맥락: 사업관리","context_영업지원":"업무 맥락: 영업지원","context_운영지원":"업무 맥락: 운영지원"}
        ax.set_yticks(range(len(vars_)),[labels.get(v,v) for v in vars_]);ax.invert_yaxis();ax.legend(loc="lower right")
        ax.set_xlabel("|표준화 평균차이| · 원래 표본의 표준편차로 계산")
        ax.set_title("매칭 결과에 남은 사전 차이를 확인합니다",loc="left",pad=16)
        fig.text(.14,.015,"실습용 데이터 · 매칭 30쌍 · 행동 완전관측 27쌍 · 점선은 점검 기준 0.10",fontsize=10)
        export(fig,"21_균형")
        for key,stem,title,ylabel in [("behavior","22_행동변화","같은 짝의 행동 점수 변화","외부 다면평가 점수 (0~100)"),
                                      ("productivity","23_생산성변화","같은 짝의 보고 1건당 소요시간 변화","분 / 보고 1건 · 낮을수록 빠름")]:
            r=summary[key];fig,ax=plt.subplots(figsize=(8,4.8))
            ax.plot([0,1],[r["treated_mean_pre"],r["treated_mean_post"]],color=orange,marker="o",linewidth=2.5,label="교육 참여")
            ax.plot([0,1],[r["control_mean_pre"],r["control_mean_post"]],color=gray,marker="o",linewidth=2.5,label="미참여 비교")
            ax.set_xticks([0,1],["교육 전 7월 27일","추적 11월 2일"]);ax.set_ylabel(ylabel)
            ax.set_title(title,loc="left",pad=18);ax.legend()
            ax.set_ylim(0,100 if key=="behavior" else max(r["treated_mean_pre"],r["control_mean_pre"])*1.22)
            for xx,yy in [(0,r["treated_mean_pre"]),(1,r["treated_mean_post"])]:
                ax.annotate(f"{yy:.2f}",(xx,yy),xytext=(0,10),textcoords="offset points",ha="center",color=orange)
            for xx,yy in [(0,r["control_mean_pre"]),(1,r["control_mean_post"])]:
                ax.annotate(f"{yy:.2f}",(xx,yy),xytext=(0,-18),textcoords="offset points",ha="center",color=gray)
            fig.text(.14,.015,f'실습용 데이터 · 완전관측 {r["n_complete_pairs"]}쌍 · {r["n_unit_clusters"]}개 단위 | 변화 차이 {r["estimate"]:.2f}, 95% CI [{r["ci95_low"]:.2f}, {r["ci95_high"]:.2f}]',fontsize=10)
            export(fig,stem)

def main():
    started=time.time();ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input-dir",type=Path,default=Path(__file__).resolve().parent/"02_준비자료")
    ap.add_argument("--output-dir",type=Path,default=Path(__file__).resolve().parent/"04_완성자료")
    ap.add_argument("--mode",choices=["all","reaction","quant"],default="all")
    ap.add_argument("--no-plots",action="store_true")
    a=ap.parse_args();a.output_dir.mkdir(parents=True,exist_ok=True)
    required=FILES if a.mode=="all" else FILES[:2] if a.mode=="reaction" else [FILES[i] for i in [0,2,3,4,5]]
    data={}
    for name in required:
        path=a.input_dir/name
        if not path.exists():raise FileNotFoundError(f"Place attachment {name} in {a.input_dir}")
        data[name]=_hrd_read_csv(path,encoding="utf-8-sig")
        assert data[name].course_id.eq(COURSE).all(),f"Wrong course in {name}"
    summary=dict(schema_version=1,course_id=COURSE,scenario_id=SCENARIO,is_synthetic=True,
      execution_status="executed_on_new_AX_data",execution_mode=a.mode,
      question_order=["교육 경험과 적용 준비는 어떠했나요?","리더의 행동은 어떻게 달라졌나요?",
                      "팀 업무 시간과 품질은 어떻게 달라졌나요?","무엇을 개선하고 어떤 조건을 보고하나요?"],
      data_boundary="NEW AX240 simulation only; copied TEXT600/RDD800 cases are separate and never joined.")
    if a.mode in ["all","reaction"]:
        summary["reaction"]=reaction_analysis(data[FILES[1]],data[FILES[0]],a.output_dir)
    if a.mode in ["all","quant"]:
        summary.update(quant_analysis(data[FILES[5]],data[FILES[0]],data[FILES[2]],data[FILES[3]],data[FILES[4]],a.output_dir))
    if a.mode=="all":
        attended=data[FILES[0]].query("attended==1").merge(data[FILES[5]],on=["leader_id","team_id","unit_id","course_id","scenario_id","is_synthetic"],validate="one_to_one")
        attended["responded"]=attended.leader_id.isin(data[FILES[1]].leader_id)
        response_check=[]
        for status,group in attended.groupby("responded"):
            response_check.append(dict(responded=bool(status),n=len(group),pre_ax_score_mean=group.pre_ax_score.mean(),data_access_mean=group.data_access_1to5.mean(),support_mean=group.manager_support_1to5.mean()))
        summary["reaction"]["pre_response_group_check"]=response_check
        summary["population"]["completed"]=int(data[FILES[0]].completed.sum())
        summary["population"]["partial"]=int(data[FILES[0]].query("attended==1 and completed==0").shape[0])
    summary["result_paths"]={"reaction_table":"03_반응_문항별집계.csv","reaction_texts":"04_반응_원문검토초안.csv",
      "propensity":"05_성향점수와선택상태.csv","matches":"06_고정매칭쌍.csv","balance":"07_공변량균형.csv",
      "did":"08_질문별_변화차이.csv","regression":"09_회귀계수.csv","attrition":"10_표본과결측.csv",
      "verification":"13_독립검증.json","execution":"14_실제실행기록.json"}
    summary["result_paths"]={k:v for k,v in summary["result_paths"].items() if k=="execution" or (a.output_dir/v).exists()}
    summary["review_conditions"]=["실습용 데이터임을 제목과 보고서에 표시","반응·행동·생산성의 지표와 표본을 구분",
       "사전 공변량만 사용","공통 지지영역·칼리퍼·균형·탈락 표본 공개",
       "95% CI와 운영단위 수 표시","2개 사전시점만으로 평행추세를 입증하지 않음",
       "시간 감소를 실제 비용 절감으로 환산하지 않음","기존 RDD800·TEXT600은 별도 사례"]
    if not a.no_plots:plots(summary,a.output_dir)
    dump(a.output_dir/"01_평가요약.json",summary)
    execution=dict(status="executed",case_id=SCENARIO,course_id=COURSE,mode=a.mode,
        executed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        elapsed_seconds=round(time.time()-started,3),python=platform.python_version(),
        numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__,matplotlib=matplotlib.__version__,
        command=f"python 06_분석실행.py --mode {a.mode} --input-dir INPUT --output-dir OUTPUT",
        input_sha256={name:sha(a.input_dir/name) for name in required},
        analysis_script_sha256=sha(Path(__file__)),network_calls=0,packages_installed=0,
        outputs={p.name:sha(p) for p in sorted(a.output_dir.iterdir()) if p.is_file() and p.name[:2] in {"01","03","04","05","06","07","08","09","10","11","13","15","16","17","18","20","21","22","23"}})
    dump(a.output_dir/"14_실제실행기록.json",execution)
    display={k:summary[k] for k in ["course_id","execution_status","population","psm","regression","behavior","productivity","quality","prepath"] if k in summary}
    print(json.dumps(native(display),ensure_ascii=False,indent=2,allow_nan=False))
if __name__=="__main__":main()
