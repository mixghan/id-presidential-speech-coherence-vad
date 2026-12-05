# RQ1-RQ3: GAMM lintasan afek & LMM koherensi. Jalankan setelah 02_features.py
library(mgcv); library(lme4); library(lmerTest); library(dplyr)
d <- read.csv("../data/features_sentence.csv") |>
  mutate(across(c(context, jenis, year), as.factor), speech_id = factor(speech_id))

# RQ1 & RQ3: lintasan valence per konteks
dv <- filter(d, !is.na(valence), coverage > 0.2)
m_val <- bam(valence ~ context + jenis + s(pos, by = context, k = 8) +
               s(pos, speech_id, bs = "fs", m = 1), data = dv, method = "fREML")
print(summary(m_val)); 
for (v in c("arousal", "dominance")) {
  f <- as.formula(paste(v, "~ context + jenis + s(pos, by = context, k = 8) + s(pos, speech_id, bs='fs', m=1)"))
  print(summary(bam(f, data = filter(d, !is.na(.data[[v]]), coverage > 0.2), method = "fREML")))
}

# RQ2 & RQ3: koherensi
dc <- filter(d, !is.na(local_coh)) |> mutate(logn = log(n_sent))
m_loc <- lmer(local_coh ~ context * jenis + logn + (1 | speech_id), data = dc)
m_glo <- lmer(global_coh ~ context * jenis + logn + (1 | speech_id), data = d)
print(summary(m_loc)); print(summary(m_glo))

# Baseline acak: koherensi asli harus > acak
print(t.test(dc$local_coh, dc$local_coh_shuffled, paired = TRUE))

# RQ4 (awal): perubahan arousal ~ koherensi lokal rendah
d4 <- d |> group_by(speech_id) |> arrange(sent_idx, .by_group = TRUE) |>
  mutate(d_arousal = abs(arousal - lag(arousal))) |> ungroup() |> filter(!is.na(d_arousal), !is.na(local_coh))
print(summary(lmer(d_arousal ~ local_coh + (1 | speech_id), data = d4)))
