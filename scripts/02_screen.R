# 02_screen.R -- title screening (same rules as the quantitative report)
suppressMessages({ library(bibliometrix); library(dplyr) })
M <- readRDS("data/work/M_raw.rds")
ti <- M$TI_raw

non_en <- "\\b(prediksi|mahasiswa|analisis|perbandingan|klasifikasi|berbasis|menggunakan|dengan|penerapan|algoritma|siswa|untuk|pada|dalam|memprediksi|implementasi|sistem|deserci.n|estudiantes|evas.o)\\b"
off    <- "\\b(older women|calcium|panel attrition|sample attrition|language attrition|vocabulary attrition|workforce)\\b"
school <- "(high school dropouts?|secondary level|high school graduation|vocational high school|career and technical education coursetaking|dropout from secondary)"

reason <- case_when(
  grepl(non_en, ti, ignore.case = TRUE, perl = TRUE) ~ "non-English title",
  grepl(off,    ti, ignore.case = TRUE, perl = TRUE) ~ "off-topic",
  grepl(school, ti, ignore.case = TRUE, perl = TRUE) ~ "school-level only",
  TRUE ~ NA_character_)

excl <- data.frame(id = M$id_oa, year = M$PY, reason = reason, title = ti)[!is.na(reason), ]
write.csv(excl, "output/tables/screening_excluded.csv", row.names = FALSE)
print(table(excl$reason))
M <- M[is.na(reason), ]
cat("Included after title screening:", nrow(M), "\n")

# Duplicate records (same work indexed twice: repository copy, reprint, proceedings
# + journal version). Found by matching normalised titles; for each pair the more
# cited / original version is kept.
dups <- data.frame(
  id = c("W4254125197", "W4377195099", "W7224717605", "W2595673487",
         "W3153782669", "W4254819789", "W7111667209"),
  kept = c("W2981531455", "W4377195123", "W4291131268", "W2386468487",
           "W4399033937", "W2765777446", "W3085643010"))
d <- M[M$id_oa %in% dups$id, c("id_oa", "PY", "TI_raw")]
excl <- rbind(excl, data.frame(id = d$id_oa, year = d$PY,
  reason = paste("duplicate of", dups$kept[match(d$id_oa, dups$id)]), title = d$TI_raw))
write.csv(excl, "output/tables/screening_excluded.csv", row.names = FALSE)
M <- M[!M$id_oa %in% dups$id, ]
cat("Included after removing", nrow(d), "duplicates:", nrow(M), "\n")
saveRDS(M, "data/work/M_screened.rds")

# PRISMA 2020 counts (identification -> screening -> included), used by the website
n_id <- nrow(readRDS("data/work/M_raw.rds"))
n_dup <- sum(startsWith(excl$reason, "duplicate"))
prisma <- data.frame(
  stage = c("records_identified_openalex", "duplicates_removed", "records_screened",
            "excluded_non_english_title", "excluded_off_topic", "excluded_school_level_only",
            "records_excluded_total", "studies_included"),
  n = c(n_id, n_dup, n_id - n_dup,
        sum(excl$reason == "non-English title"), sum(excl$reason == "off-topic"),
        sum(excl$reason == "school-level only"), sum(!startsWith(excl$reason, "duplicate")), nrow(M)))
write.csv(prisma, "output/tables/prisma_counts.csv", row.names = FALSE)
print(prisma)
