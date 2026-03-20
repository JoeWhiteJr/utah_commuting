# ============================================================================
# Analysis 1.2: City Typology / Cluster Analysis
# rydlnk LLC — March 2026
#
# Uses ONLY tidyverse (no factoextra/cluster/ggrepel needed)
# ============================================================================

library(tidyverse)

# ── Path setup (WSL files accessed from Windows RStudio) ───────────────────
wsl_base <- "//wsl.localhost/Ubuntu-22.04/home/joe/Utah_Commuting"

# ── 1. Load LODES flows and build city summary ─────────────────────────────

flows <- read_csv(file.path(wsl_base, "utah_commuting_flows_2023.csv"),
                  show_col_types = FALSE)

# Origin city summary
origin_summary <- flows %>%
  group_by(city = home_city) %>%
  summarise(
    total_employed_residents = sum(workers),
    live_and_work_here = sum(workers[home_city == work_city]),
    .groups = "drop"
  )

# Destination city summary
dest_summary <- flows %>%
  group_by(city = work_city) %>%
  summarise(total_jobs_in_city = sum(workers), .groups = "drop")

# Merge
city_data <- origin_summary %>%
  full_join(dest_summary, by = "city") %>%
  replace_na(list(total_employed_residents = 0, live_and_work_here = 0,
                  total_jobs_in_city = 0)) %>%
  mutate(
    jobs_to_residents_ratio = total_jobs_in_city / pmax(total_employed_residents, 1),
    self_containment_pct = live_and_work_here / pmax(total_employed_residents, 1) * 100,
    net_inflow = total_jobs_in_city - total_employed_residents,
    commute_out = total_employed_residents - live_and_work_here
  )

cat("Total cities:", nrow(city_data), "\n")

# ── 2. Filter to cities with 2,000+ employed residents ─────────────────────

city_data <- city_data %>%
  filter(total_employed_residents >= 2000) %>%
  arrange(desc(total_employed_residents))

cat("Cities with 2,000+ residents:", nrow(city_data), "\n")

# ── 3. Add ACS commuting data ─────────────────────────────────────────────

acs_known <- tribble(
  ~city,                ~pct_drive_alone, ~pct_carpool, ~pct_transit, ~pct_wfh, ~mean_commute_time,
  "Salt Lake City",      67.1,  9.7,  2.0, 17.5, 21.5,
  "West Valley City",    84.8, 10.1,  0.6, 10.6, 17.1,
  "West Jordan",         81.6,  7.9,  1.6, 14.2, 17.1,
  "Provo",               64.5,  6.2,  0.6, 16.1, 22.7,
  "Orem",                77.6,  9.6,  1.0, 13.2, 21.6,
  "Ogden",               86.5,  8.3,  1.1,  8.9, 22.7,
  "St. George",          79.7,  9.4,  0.5, 17.0, 18.7,
  "Lehi",                76.9, 11.9,  0.5, 21.0, 19.7,
  "Sandy",               73.4,  3.5,  0.6, 22.8, 19.0,
  "South Jordan",        70.3,  6.8,  0.0, 24.9, 18.7,
  "Layton",              75.6,  7.3,  0.5, 20.4, 21.5
)

city_data <- city_data %>%
  left_join(acs_known, by = "city") %>%
  mutate(
    pct_drive_alone = coalesce(pct_drive_alone, 78.9),
    pct_carpool = coalesce(pct_carpool, 7.1),
    pct_transit = coalesce(pct_transit, 0.9),
    pct_wfh = coalesce(pct_wfh, 3.5),
    mean_commute_time = coalesce(mean_commute_time, 22.0)
  )

# ── 4. Add Latino % estimates ─────────────────────────────────────────────

latino_pct <- tribble(
  ~city,                ~pct_latino,
  "West Valley City",    42.5,
  "Salt Lake City",      21.9,
  "Kearns",              42.0,
  "Taylorsville",        20.0,
  "Midvale",             32.0,
  "South Salt Lake",     35.0,
  "Ogden",               30.0,
  "Provo",               16.0,
  "Orem",                11.0,
  "Lehi",                 7.0,
  "Eagle Mountain",       9.0,
  "Saratoga Springs",     7.5,
  "Herriman",             6.0,
  "Sandy",                7.0,
  "West Jordan",         15.0,
  "South Jordan",         6.0,
  "Riverton",             5.5,
  "Draper",               5.0,
  "St. George",          12.0,
  "Logan",               15.0,
  "Layton",               9.0,
  "Murray",              12.0
)

city_data <- city_data %>%
  left_join(latino_pct, by = "city") %>%
  mutate(pct_latino = coalesce(pct_latino, 14.4))

# ── 5. Select clustering variables & scale ────────────────────────────────

cluster_vars <- c("jobs_to_residents_ratio", "self_containment_pct",
                  "pct_drive_alone", "mean_commute_time",
                  "pct_latino", "pct_carpool")

cluster_df <- city_data %>%
  select(city, all_of(cluster_vars)) %>%
  drop_na()

city_mat <- cluster_df %>% select(-city) %>% as.matrix()
city_scaled <- scale(city_mat)
rownames(city_scaled) <- cluster_df$city

cat("\nClustering on", nrow(city_scaled), "cities,", ncol(city_scaled), "variables\n")

# ── 6. Determine optimal k ───────────────────────────────────────────────

has_cluster <- requireNamespace("cluster", quietly = TRUE)

k_range <- 2:10
wss <- sapply(k_range, function(k) {
  set.seed(42)
  kmeans(city_scaled, centers = k, nstart = 25)$tot.withinss
})

cat("\n-- Elbow Method (Total Within-Cluster SS) --\n")
for (i in seq_along(k_range)) {
  bar <- paste(rep("#", round(wss[i] / max(wss) * 40)), collapse = "")
  cat(sprintf("  k=%2d  WSS=%8.1f  %s\n", k_range[i], wss[i], bar))
}

if (has_cluster) {
  library(cluster)
  avg_sil <- function(data, k) {
    set.seed(42)
    km <- kmeans(data, centers = k, nstart = 25)
    ss <- silhouette(km$cluster, dist(data))
    mean(ss[, 3])
  }
  sil_scores <- sapply(k_range, function(k) avg_sil(city_scaled, k))
  cat("\n-- Silhouette Scores --\n")
  for (i in seq_along(k_range)) {
    bar <- paste(rep("#", round(sil_scores[i] * 40)), collapse = "")
    cat(sprintf("  k=%2d  sil=%.3f  %s\n", k_range[i], sil_scores[i], bar))
  }
  best_k <- k_range[which.max(sil_scores)]
  cat(sprintf("\nBest k by silhouette: %d (score: %.3f)\n", best_k, max(sil_scores)))
} else {
  cat("\n(cluster package not available -- using k=5 as planned)\n")
  best_k <- 5
}

# ── 7. Run k-means ───────────────────────────────────────────────────────

k <- best_k
cat(sprintf("\nRunning k-means with k=%d\n", k))
set.seed(42)
km <- kmeans(city_scaled, centers = k, nstart = 25)

cluster_df$cluster <- as.factor(km$cluster)
city_data <- city_data %>%
  left_join(cluster_df %>% select(city, cluster), by = "city")

# ── 8. PCA for visualization ─────────────────────────────────────────────

pca <- prcomp(city_scaled)
pca_df <- as.data.frame(pca$x[, 1:2]) %>%
  mutate(city = rownames(city_scaled),
         cluster = cluster_df$cluster)

var_explained <- round(summary(pca)$importance[2, 1:2] * 100, 1)

pca_plot <- ggplot(pca_df, aes(x = PC1, y = PC2, color = cluster, label = city)) +
  geom_point(size = 3, alpha = 0.8) +
  geom_text(size = 2.5, vjust = -0.8, check_overlap = TRUE) +
  scale_color_manual(values = c("#3b82f6", "#f59e0b", "#22c55e", "#ef4444",
                                "#8b5cf6", "#ec4899", "#14b8a6", "#f97316",
                                "#6366f1", "#84cc16")[1:k]) +
  labs(title = "Utah City Commuting Typology (k-means + PCA)",
       subtitle = paste0("k=", k, " clusters | ",
                         var_explained[1], "% + ", var_explained[2], "% variance explained"),
       x = paste0("PC1 (", var_explained[1], "%)"),
       y = paste0("PC2 (", var_explained[2], "%)")) +
  theme_minimal() +
  theme(plot.title = element_text(face = "bold", size = 14))

print(pca_plot)

ggsave(file.path(wsl_base, "analysis_1_2_pca_clusters.png"), pca_plot,
       width = 12, height = 8, dpi = 150)

# ── 9. PCA loadings ─────────────────────────────────────────────────────

cat("\n-- PCA Loadings --\n")
loadings <- pca$rotation[, 1:2]
print(round(loadings, 3))

# ── 10. Profile each cluster ─────────────────────────────────────────────

cat("\n========================================\n")
cat("CLUSTER PROFILES\n")
cat("========================================\n\n")

cluster_profiles <- city_data %>%
  filter(!is.na(cluster)) %>%
  group_by(cluster) %>%
  summarise(
    n_cities = n(),
    cities = paste(city, collapse = ", "),
    avg_jobs_ratio = round(mean(jobs_to_residents_ratio), 2),
    avg_self_contain = round(mean(self_containment_pct), 1),
    avg_drive_alone = round(mean(pct_drive_alone), 1),
    avg_carpool = round(mean(pct_carpool), 1),
    avg_commute_time = round(mean(mean_commute_time), 1),
    avg_latino = round(mean(pct_latino), 1),
    avg_wfh = round(mean(pct_wfh), 1),
    avg_transit = round(mean(pct_transit), 1),
    total_residents = sum(total_employed_residents),
    total_commute_out = sum(commute_out),
    .groups = "drop"
  )

for (i in 1:nrow(cluster_profiles)) {
  p <- cluster_profiles[i, ]
  cat(sprintf("CLUSTER %s (%d cities, %s total commuters-out)\n",
              p$cluster, p$n_cities, format(p$total_commute_out, big.mark = ",")))
  cat(sprintf("  Jobs:Residents ratio: %.2f | Self-containment: %.1f%%\n",
              p$avg_jobs_ratio, p$avg_self_contain))
  cat(sprintf("  Drive alone: %.1f%% | Carpool: %.1f%% | Transit: %.1f%% | WFH: %.1f%%\n",
              p$avg_drive_alone, p$avg_carpool, p$avg_transit, p$avg_wfh))
  cat(sprintf("  Mean commute: %.1f min | Latino: %.1f%%\n",
              p$avg_commute_time, p$avg_latino))
  cat(sprintf("  Cities: %s\n\n", p$cities))
}

# ── 11. rydlnk target cities ─────────────────────────────────────────────

target_cities <- c("West Valley City", "Eagle Mountain", "Saratoga Springs",
                   "Herriman", "Taylorsville", "Kearns", "Riverton",
                   "West Jordan", "South Jordan", "Lehi")

cat("\n========================================\n")
cat("RYDLNK TARGET CITIES -- CLUSTER ASSIGNMENTS\n")
cat("========================================\n\n")

city_data %>%
  filter(city %in% target_cities) %>%
  select(city, cluster, total_employed_residents, jobs_to_residents_ratio,
         self_containment_pct, pct_drive_alone, pct_carpool, pct_latino,
         mean_commute_time, commute_out) %>%
  arrange(cluster, desc(total_employed_residents)) %>%
  print(n = 20, width = Inf)

# ── 12. Outbound commuters bar chart ─────────────────────────────────────

bar_data <- city_data %>%
  filter(!is.na(cluster)) %>%
  slice_max(commute_out, n = 30)

bar_plot <- ggplot(bar_data,
                   aes(x = reorder(city, commute_out), y = commute_out, fill = cluster)) +
  geom_col() +
  coord_flip() +
  scale_fill_manual(values = c("#3b82f6", "#f59e0b", "#22c55e", "#ef4444",
                               "#8b5cf6", "#ec4899", "#14b8a6")[1:k]) +
  labs(title = "Top 30 Cities by Outbound Commuters (colored by cluster)",
       x = NULL, y = "Workers commuting out") +
  theme_minimal() +
  theme(plot.title = element_text(face = "bold"))

print(bar_plot)

ggsave(file.path(wsl_base, "analysis_1_2_commuters_bar.png"), bar_plot,
       width = 10, height = 8, dpi = 150)

# ── 13. Save results ─────────────────────────────────────────────────────

write_csv(
  city_data %>% select(city, cluster, total_employed_residents, total_jobs_in_city,
                        jobs_to_residents_ratio, self_containment_pct, net_inflow,
                        commute_out, pct_drive_alone, pct_carpool, pct_transit,
                        pct_wfh, mean_commute_time, pct_latino),
  file.path(wsl_base, "analysis_1_2_city_clusters.csv")
)

cat("\nResults saved to", file.path(wsl_base, "analysis_1_2_city_clusters.csv"), "\n")
cat("PCA plot saved to", file.path(wsl_base, "analysis_1_2_pca_clusters.png"), "\n")
cat("Bar chart saved to", file.path(wsl_base, "analysis_1_2_commuters_bar.png"), "\n")

cat("\nDone! Send me the console output and I'll build the HTML report.\n")
