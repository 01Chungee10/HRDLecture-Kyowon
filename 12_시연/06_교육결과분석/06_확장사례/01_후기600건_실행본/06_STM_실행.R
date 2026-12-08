# HRD_KOREAN_TABLE_IO_BEGIN
# 표 항목만 한글로 입출력하고 모형 내부 변수는 유지합니다.
hrd_labels <- stats::setNames(c("주제1구성비","주제2구성비","주제3구성비","주제4구성비","주제수","절대표준화평균차이","보정추정값","집계기준","분석용도","기준일","교육배정여부","교육배정기준점","교육없이발생할변화차이가정","교육참석여부","작성자가의도한해석(정답아님)","기준점주변분석범위","사전기준일","사후행동점수","사전행동점수","사업맥락","후보과제번호","95%신뢰구간상한","95%신뢰구간하한","신뢰구간상한","신뢰구간하한","설명명확성(1~5점)","군집","주관식의견","비교번호","수료여부","분석단위","비교집단변화","비교대상번호","비교집단평균","비교집단사후평균","비교집단사전평균","비교대상사후값","비교대상사전값","비교대상성향점수","비교대상팀","수렴여부","과정종료일","과정번호","과정시작일","사전변수측정시점","현재역량(1~5점)","자료접근성(1~5점)","자료준비도","자료준비도(1~5점)","정의","분모","변화차이","문서번호","기준이상문서수","영역","검토초안분류","모형추정반복횟수","기대정서점수","불안걱정정서점수","불평정서점수","정서명","정서없음점수","추정값","기준점에서의차이","주제구분도평균","타인평가관측여부","실행가능성","실행가능성(1~5점)","피드백시점","최종오류율(%)","최종오류보고서건수","집단간차이점검필요(0.1초과)","점검표시기준","점검대상문서수","후속점검일","빈도와고유성기준대표어","비교시작시점","참석시간","사람의검토필요","중요도(1~5점)","공통비교범위포함","추론방법","해석","면담번호","안내일","교육안내대상여부","실습용가상자료여부","문항","담당업무","기준0.4이상정서명","기준0.4이상정서점수","항목명","분류상태","팀장번호","팀장경력(년)","로그오즈값","로그오즈거리","주요장애요인","상사지원(1~5점)","매칭여부","평균","평균(1~5점)","비교집단평균변화","참여집단평균변화","평균비중","의미","측정시기","중앙값(1~5점)","보고서당소요시간(분)","결측여부","결측사유","표본수","완전관측쌍수","비교집단수","제외쌍수","문항결측수","팀장또는팀수","기준점미만표본수","매칭쌍수","결측수","긍정응답수(4~5점)","응답건수","기준점이상표본수","1점응답수","2점응답수","3점응답수","4점응답수","5점응답수","참여집단수","조직단위집락수","유효응답수","상사유효평가수","동료유효평가수","부하유효평가수","본인유효평가수","요구격차","교육필요도점수","어려움표현","교육외필요조건","교육외지원","목표1점수(100점)","목표2점수(100점)","목표3점수(100점)","목표4점수(100점)","관측값","관측일","확인한문제","결과지표","유의확률","진행속도적절성(1~5점)","매칭쌍번호","교육참여여부","측정기간(일)","대상자번호","계획값","도움표현","유효응답중긍정비율(%)","긍정비율95%구간상한","긍정비율95%구간하한","실습유용성(1~5점)","사전인공지능활용점수","사전보고서당소요시간(분)","사전변수","선호하는학습지원","사전인공지능사용경험","교육전인공지능사용경험","사전인공지능학습시간","우선순위","확률기준대표어","업무절차표준화(1~5점)","프로파일","성향점수","문항01점수","문항02점수","문항03점수","문항04점수","문항05점수","문항06점수","문항07점수","문항08점수","인용문","직전사전평가이후평가자변경","평가자번호","평가자변경평가지수","평가자관계","평가자유형","원문에서확인할표현","업무관련성(1~5점)","보고서건수","시간당보고서건수","요청일","요청번호","요청자역할","응답자번호","응답번호","포함된재작업시간","교육전직무","같은문장응답수","표본구분","사례번호","타인평가점수(100점)","상사평가점수(100점)","동료평가점수(100점)","부하평가점수(100점)","본인평가점수(100점)","표준편차","표준편차(1~5점)","표준오차","이분산보정표준오차","주제내일관성평균","참석차시수","가정보정95%구간상한","가정보정95%구간하한","표준화평균차이","자료유형","발언자역할","처리상태","제출여부","제출일","티분포자유도","월간업무시간","업무명","팀번호","팀명","팀인원","교육전근속기간(년)","모형항목","원문","주제검토후보","문서별주제비중","판정기준","비교종료시점","추출어","추출어목록","상위단어","주제번호","주제1비중","주제2비중","주제3비중","주제4비중","주제참고분류","총업무시간","교육요청","현업적용계획(1~5점)","참여대상변화","참여대상번호","참여집단평균","참여집단사후평균","참여집단사전평균","참여대상사후값","참여대상사전값","참여대상성향점수","참여대상팀","유형","불확실성범위","단위","조직단위번호","매칭되지않은이유","활용과한계","변수명","측정시점","원문행번호"), c("1","2","3","4","K","abs_smd","adjusted_estimate","aggregation_rule","analysis_role","as_of","assigned","assignment_cutoff","assumed_untreated_differential_change","attended","author_intended_reading_not_gold_label","bandwidth","baseline_date","behavior_score_post","behavior_score_pre","business_context","candidate_id","ci95_high","ci95_low","ci_high","ci_low","clarity_1to5","cluster","comment","comparison_id","completed","content_level","control_change","control_id","control_mean","control_mean_post","control_mean_pre","control_post","control_pre","control_ps","control_team","converged","course_end","course_id","course_start","covariate_measured_at","current_skill_1to5","data_access_1to5","data_readiness","data_readiness_1to5","definition","denominator","did","document_id","documents_at_or_above_threshold","domain","draft_label","em_iterations","emotion_anticipation_score","emotion_anxiety_worry_score","emotion_complaint_score","emotion_label","emotion_no_emotion_score","estimate","estimated_jump","exclusivity_mean","external_score_observed","feasibility","feasibility_1to5","feedback_at","final_error_rate_percent","final_error_reports","flag_abs_smd_gt_point1","flag_definition","flagged_documents","followup_date","frex_words","from_wave","hours_attended","human_review_required","importance_1to5","in_common_support","inference","interpretation","interview_id","invitation_date","invited","is_synthetic","item","job_scope","kote_labels_at_0.4","kote_scores_at_0.4","label","label_status","leader_id","leader_tenure_years","logit","logit_distance","main_barrier","manager_support_1to5","matched","mean","mean_1to5","mean_change_control","mean_change_treated","mean_proportion","meaning","measurement_time","median_1to5","minutes_per_report","missing","missing_reason","n","n_complete_pairs","n_control","n_excluded_pairs","n_item_missing","n_leaders_or_teams","n_left","n_matched_pairs","n_missing","n_positive_4or5","n_responses","n_right","n_score_1","n_score_2","n_score_3","n_score_4","n_score_5","n_treated","n_unit_clusters","n_valid","n_valid_manager","n_valid_peer","n_valid_report","n_valid_self","need_gap","need_score","negative_cues","nontraining_requirement","nontraining_support","o1_100","o2_100","o3_100","o4_100","observed","observed_date","observed_problem","outcome","p_value","pace_1to5","pair_id","participated","period_days","person_id","planned","positive_cues","positive_percent_valid","positive_wilson95_high","positive_wilson95_low","practice_1to5","pre_ax_score","pre_minutes_per_report","pre_variable","preferred_learning_support","prior_ai_experience","prior_ai_experience_pre","prior_ai_hours","priority","probability_words","process_standard_1to5","profile","propensity","q01","q02","q03","q04","q05","q06","q07","q08","quote","rater_changed_from_pre2","rater_id","rater_replacement_forms","rater_role","rater_type","regex_observed_in_text","relevance_1to5","report_count","reports_per_hour","request_date","request_id","requester_role","respondent_id","response_id","rework_hours_included","role_pre","same_text_n","sample","scenario_id","score_external_100","score_manager_100","score_peer_100","score_report_100","score_self_100","sd","sd_1to5","se","se_hc3","semantic_coherence_mean","sessions_attended","shifted_ci95_high","shifted_ci95_low","smd","source_type","speaker_role","status","submitted","submitted_date","t_df","task_hours_monthly","task_name","team_id","team_name","team_size","tenure_years_pre","term","text","theme_candidates","theta","threshold","to_wave","token","tokens","top_words","topic","topic_1_proportion","topic_2_proportion","topic_3_proportion","topic_4_proportion","topic_hint","total_hours","training_request","transfer_plan_1to5","treated_change","treated_id","treated_mean","treated_mean_post","treated_mean_pre","treated_post","treated_pre","treated_ps","treated_team","type","uncertainty_scope","unit","unit_id","unmatched_reason","use_and_limit","variable","wave_id",""))
hrd_internal <- stats::setNames(names(hrd_labels), unname(hrd_labels))
hrd_read_csv <- function(...) {
  args <- list(...); args$check.names <- FALSE
  value <- do.call(utils::read.csv, args)
  names(value) <- vapply(names(value), function(k) if (k %in% names(hrd_internal)) unname(hrd_internal[[k]]) else k, character(1))
  value
}
hrd_write_csv <- function(x, file="", ...) {
  names(x) <- vapply(names(x), function(k) if (k %in% names(hrd_labels)) unname(hrd_labels[[k]]) else k, character(1))
  utils::write.csv(x, file=file, ...)
  if (is.character(file) && length(file)==1 && nzchar(file) && file.exists(file)) {
    bytes <- readBin(file, "raw", n=file.info(file)$size)
    bom <- as.raw(c(239,187,191))
    if (length(bytes)<3 || !identical(bytes[1:3],bom)) writeBin(c(bom,bytes),file)
  }
}
# HRD_KOREAN_TABLE_IO_END

# Actual structural topic models with document-level covariates.
# No package installation occurs here. Set R_LIBS_USER for an isolated library.
args <- commandArgs(trailingOnly=TRUE)
script_arg <- grep("^--file=", commandArgs(FALSE), value=TRUE)
script_dir <- if(length(script_arg)) dirname(normalizePath(sub("^--file=", "", script_arg[1]))) else getwd()
input <- if(length(args)>=1) args[1] else file.path(script_dir,"02_교육후기.csv")
output <- if(length(args)>=2) args[2] else file.path(script_dir,"07_실행결과","02_STM")
for(p in c("stm","jsonlite")) if(!requireNamespace(p,quietly=TRUE)) stop(paste("필요 패키지가 없습니다:",p))
library(stm)
dir.create(output,recursive=TRUE,showWarnings=FALSE)
set.seed(20261201)
started <- Sys.time()
meta <- hrd_read_csv(input, fileEncoding="UTF-8-BOM", stringsAsFactors=FALSE)
stopifnot(nrow(meta)>50, !anyDuplicated(meta$document_id), all(meta$is_synthetic==1))
meta$role_pre <- factor(meta$role_pre,levels=c("office","frontline"))
meta$prior_ai_experience_pre <- as.integer(meta$prior_ai_experience_pre)
# Corpus tokens are direct observable string matches defined in 03_전처리사전.csv.
# The synthetic generator's latent theme choices never enter the model.
tokens <- strsplit(meta$tokens," ",fixed=TRUE)
vocab <- sort(unique(unlist(tokens)))
documents <- lapply(tokens,function(x) {
  z <- table(match(x,vocab)); rbind(as.integer(names(z)),as.integer(z))
})
prep <- prepDocuments(documents,vocab,meta,lower.thresh=4)
documents <- prep$documents; vocab <- prep$vocab; meta <- prep$meta
stopifnot(length(documents)==nrow(meta),all(vapply(documents,function(x)sum(x[2,])>0,logical(1))))

prevalence <- ~role_pre + prior_ai_experience_pre + tenure_years_pre
# K=4 was selected as a fixed teaching specification before observing fitted output.
# K=3 and K=5 are diagnostics, not a result-selected replacement.
fit <- stm(documents,vocab,K=4,prevalence=prevalence,data=meta,
           init.type="Spectral",seed=20261201,max.em.its=100,verbose=FALSE)
effect <- estimateEffect(1:4~role_pre+prior_ai_experience_pre+tenure_years_pre,
                         stmobj=fit,metadata=meta,uncertainty="Global",nsims=50)
contrast <- plot(effect,"prior_ai_experience_pre",method="difference",
                 cov.value1=1,cov.value2=0,topics=1:4,model=fit,
                 nsims=1000,omit.plot=TRUE)
ci <- do.call(rbind,contrast$cis)
contrast_table <- data.frame(topic=1:4,estimate=unlist(contrast$means),
                            ci_low=ci[,1],ci_high=ci[,2])
hrd_write_csv(contrast_table,file.path(output,"02_사전경험_토픽비중차이.csv"),row.names=FALSE,fileEncoding="UTF-8")
topic_labels <- labelTopics(fit,n=7)
topics <- data.frame(topic=1:4,mean_proportion=colMeans(fit$theta),
                    probability_words=apply(topic_labels$prob,1,paste,collapse=" · "),
                    frex_words=apply(topic_labels$frex,1,paste,collapse=" · "))
hrd_write_csv(topics,file.path(output,"01_토픽_상위단어.csv"),row.names=FALSE,fileEncoding="UTF-8")
hrd_write_csv(cbind(meta[,c("document_id","role_pre","prior_ai_experience_pre")],fit$theta),
          file.path(output,"03_문서별토픽비중.csv"),row.names=FALSE,fileEncoding="UTF-8")
thoughts <- findThoughts(fit,texts=meta$text,topics=1:4,n=3)
representatives <- do.call(rbind,lapply(1:4,function(k) {
  ids <- thoughts$index[[k]]
  data.frame(topic=k,document_id=meta$document_id[ids],text=meta$text[ids],theta=fit$theta[ids,k])
}))
hrd_write_csv(representatives,file.path(output,"04_토픽별대표원문.csv"),row.names=FALSE,fileEncoding="UTF-8")

# Content covariate is a separate fitted model. Its topic IDs are NOT aligned
# automatically to the prevalence-only model.
content_fit <- stm(documents,vocab,K=4,prevalence=prevalence,content=~role_pre,
                   data=meta,init.type="Spectral",seed=20261201,
                   max.em.its=100,verbose=FALSE)
content_beta <- content_fit$beta$logbeta
content_words <- do.call(rbind,lapply(seq_along(content_beta),function(level) {
  b <- exp(content_beta[[level]])
  data.frame(content_level=levels(meta$role_pre)[level],topic=1:4,
             top_words=vapply(1:4,function(k)paste(vocab[order(b[k,],decreasing=TRUE)[1:8]],collapse=" · "),character(1)))
}))
hrd_write_csv(content_words,file.path(output,"05_직무별표현_별도모형.csv"),row.names=FALSE,fileEncoding="UTF-8")

diagnostics <- lapply(c(3,4,5),function(k) {
  m <- if(k==4) fit else stm(documents,vocab,K=k,prevalence=prevalence,data=meta,
       init.type="Spectral",seed=20261201,max.em.its=100,verbose=FALSE)
  data.frame(K=k,semantic_coherence_mean=mean(semanticCoherence(m,documents=documents)),
             exclusivity_mean=mean(exclusivity(m)),
             em_iterations=length(m$convergence$bound),
             converged=isTRUE(m$convergence$converged))
})
diagnostic_table <- do.call(rbind,diagnostics)
hrd_write_csv(diagnostic_table,file.path(output,"06_K비교_진단.csv"),row.names=FALSE,fileEncoding="UTF-8")
# Random-initialization sensitivity: report magnitude, without claiming topic
# identities match automatically across seeds.
alt <- stm(documents,vocab,K=4,prevalence=prevalence,data=meta,
           init.type="Random",seed=20261202,max.em.its=300,verbose=FALSE)
stability <- list(reference_init="Spectral",alternative_init="Random",alternative_seed=20261202,
                  alternative_max_iterations=300,
                  reference_mean_coherence=mean(semanticCoherence(fit,documents)),
                  alternative_mean_coherence=mean(semanticCoherence(alt,documents)),
                  alternative_converged=isTRUE(alt$convergence$converged),
                  note="Topic IDs may permute. Inspect words and representative documents before matching topics.")

saveRDS(list(model=fit,effect=effect,content_model=content_fit,metadata=meta,vocab=vocab,
             documents=documents),file.path(output,"07_STM_모형.rds"))
capture.output(sessionInfo(),file=file.path(output,"08_R_실행환경.txt"))
summary <- list(status="executed",method="R stm structural topic model",documents=nrow(meta),
               vocabulary=length(vocab),K=4,seed=20261201,
               prevalence="~ role_pre + prior_ai_experience_pre + tenure_years_pre",
               content="~ role_pre (separate fitted model)",
               uncertainty="estimateEffect Global, nsims=50; contrast simulation nsims=1000, 95% intervals",
               contrast="prior AI experience 1 minus 0; other variables held at package default medians",
               causal_interpretation=FALSE,synthetic_data=TRUE,
               no_join_with_240_leader_data=TRUE,
               input_md5=unname(tools::md5sum(input)),
               elapsed_seconds=as.numeric(difftime(Sys.time(),started,units="secs")),
               stm_version=as.character(packageVersion("stm")),
               prevalence_converged=isTRUE(fit$convergence$converged),
               content_converged=isTRUE(content_fit$convergence$converged),
               topics=topics,contrast_table=contrast_table,K_diagnostics=diagnostic_table,
               stability=stability)
jsonlite::write_json(summary,file.path(output,"09_STM_실행요약.json"),auto_unbox=TRUE,pretty=TRUE)
cat(jsonlite::toJSON(summary,auto_unbox=TRUE,pretty=TRUE))
