# example.R — Apply the dosing toolkit to the synthetic cohort in R.
#
# Mirrors python/example.py: computes Cockcroft-Gault CrCl for every
# patient, assigns a renal band, prints a summary, and saves a figure.
#
# Run from the R/ directory:
#   Rscript example.R
#
# Uses base R + ggplot2 (install.packages("ggplot2") if needed).

source("dosing.R")
library(ggplot2)

data_path <- "../data/synthetic_cohort.csv"
fig_path  <- "../figures/renal_function_distribution_R.png"

df <- read.csv(data_path, stringsAsFactors = FALSE)

df$is_female <- df$sex == "F"
df$dose_wt <- mapply(dosing_weight, df$weight_kg, df$height_cm, df$is_female)
df$crcl <- mapply(cockcroft_gault, df$age_years, df$dose_wt,
                  df$serum_creatinine_mg_dl, df$is_female)
df$category <- sapply(df$crcl, renal_category)

cat_levels <- c("normal", "mild", "moderate", "severe", "kidney_failure")
df$category <- factor(df$category, levels = cat_levels)

# --- summary ---
cat(sprintf("Cohort size: %d\n", nrow(df)))
tab <- table(df$category)
for (c in cat_levels) {
  n <- ifelse(is.na(tab[c]), 0, tab[c])
  cat(sprintf("  %-16s %4d  (%4.1f%%)\n", c, n, 100 * n / nrow(df)))
}
flagged <- sum(df$crcl < 60)
cat(sprintf("\n%d patients (%.1f%%) have CrCl < 60 -> flag for dose review.\n",
            flagged, 100 * flagged / nrow(df)))

# --- figure ---
p <- ggplot(df, aes(x = crcl)) +
  geom_histogram(bins = 25, fill = "#264653", colour = "white") +
  geom_vline(xintercept = 60, colour = "#e76f51",
             linetype = "dashed", linewidth = 1) +
  labs(title = "Synthetic inpatient cohort — creatinine clearance",
       subtitle = "Dashed line = CrCl 60 mL/min dose-review threshold",
       x = "Estimated CrCl (mL/min)", y = "Patients") +
  theme_minimal(base_size = 12)

ggsave(fig_path, p, width = 7, height = 4.2, dpi = 130)
cat(sprintf("\nSaved figure to %s\n", fig_path))
