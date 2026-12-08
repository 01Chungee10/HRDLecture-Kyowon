# Measurement and association example with simulated data only.
# Run: Rscript "02_구조방정식_실습.R"
# One-time setup in R: install.packages("lavaan")
if (!requireNamespace("lavaan", quietly = TRUE)) {
  stop('Install lavaan first: install.packages("lavaan")', call. = FALSE)
}

set.seed(270105)
n <- 300
confidence <- rnorm(n)
transfer <- 0.45 * confidence + rnorm(n, sd = 0.9)
data <- data.frame(
  procedure = 0.8 * confidence + rnorm(n, sd = 0.5),
  tool = 0.7 * confidence + rnorm(n, sd = 0.6),
  correction = 0.65 * confidence + rnorm(n, sd = 0.6),
  template = 0.8 * transfer + rnorm(n, sd = 0.5),
  source_check = 0.75 * transfer + rnorm(n, sd = 0.5),
  exception_log = 0.65 * transfer + rnorm(n, sd = 0.6)
)

model <- '
  confidence =~ procedure + tool + correction
  transfer   =~ template + source_check + exception_log
  transfer   ~ confidence
'
fit <- lavaan::sem(model, data = data, std.lv = TRUE)
if (!lavaan::lavInspect(fit, "converged")) {
  stop("Model did not converge.", call. = FALSE)
}
cat("Scope: simulated teaching example, n =", n, "\n")
print(round(lavaan::fitMeasures(fit, c("cfi", "tli", "rmsea", "srmr")), 3))
estimates <- lavaan::standardizedSolution(fit, ci = TRUE)
print(estimates[estimates$op == "~", c("lhs", "rhs", "est.std", "ci.lower", "ci.upper")], row.names = FALSE)
cat("Interpretation: association in the generated data.\n")
