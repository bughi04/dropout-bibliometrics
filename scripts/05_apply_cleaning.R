# 05_apply_cleaning.R -- put the OpenRefine-cleaned fields back into the bibliometrix
# data frame and turn cited-reference IDs into readable bibliometrix CR strings.
read_gz <- function(p) paste(readLines(gzfile(p, encoding = "UTF-8"), warn = FALSE, encoding = "UTF-8"), collapse = "\n")
suppressMessages({ library(bibliometrix); library(dplyr); library(jsonlite) })
M <- readRDS("data/work/M_screened.rds")

collapse_by <- function(d, uniq = FALSE) {
  d %>% group_by(record_id) %>%
    summarise(v = paste(if (uniq) unique(value) else value, collapse = ";"), .groups = "drop")
}

# --- keywords (DE): OpenRefine output, duplicates inside a record removed -------------
kw <- read.csv("data/clean/keywords_clean.csv", encoding = "UTF-8")
k  <- collapse_by(kw, uniq = TRUE)
M$DE <- k$v[match(M$id_oa, k$record_id)]
M$DE[is.na(M$DE)] <- ""

# --- affiliations (C1 / AU_UN) --------------------------------------------------------
af <- read.csv("data/clean/affiliations_clean.csv", encoding = "UTF-8")
a  <- collapse_by(af)
M$C1 <- a$v[match(M$id_oa, a$record_id)]
M$AU_UN <- M$C1

# --- authors: merged display names -> one short form (AU) per person ------------------
au0 <- read.csv("openrefine/input/authors.csv", encoding = "UTF-8")
au1 <- read.csv("data/clean/authors_clean.csv", encoding = "UTF-8")
au  <- au0 %>% rename(original = value) %>% mutate(clean = au1$value)
changed <- au %>% filter(original != clean)
canon_form <- au %>% filter(original == clean) %>% select(clean, au_form) %>% distinct(clean, .keep_all = TRUE)
for (i in seq_len(nrow(changed))) {
  r <- changed[i, ]
  new <- canon_form$au_form[match(r$clean, canon_form$clean)]
  if (is.na(new) || is.na(r$au_form)) next
  k <- which(M$id_oa == r$record_id)
  parts <- strsplit(M$AU[k], ";", fixed = TRUE)[[1]]
  parts[r$position] <- new
  M$AU[k] <- paste(parts, collapse = ";")
  cat("author merged:", r$au_form, "->", new, "\n")
}

# --- cited references -----------------------------------------------------------------
refs <- fromJSON(read_gz("data/raw/openalex_cited_references.json.gz"), simplifyVector = FALSE)$results
ns   <- asNamespace("bibliometrix")
cr_of <- vapply(refs, function(w) { s <- ns$build_single_cr(w); if (is.na(s)) "" else s }, "")
names(cr_of) <- sub("https://openalex.org/", "", vapply(refs, function(w) w$id, ""))
ref_year <- vapply(refs, function(w) if (is.null(w$publication_year)) NA_integer_ else as.integer(w$publication_year), 1L)
names(ref_year) <- names(cr_of)
saveRDS(list(cr = cr_of, year = ref_year,
             title = setNames(vapply(refs, function(w) if (is.null(w$display_name)) "" else w$display_name, ""), names(cr_of))),
        "data/work/ref_lookup.rds")

M$CRids <- M$CR
M$CR <- vapply(strsplit(M$CRids, ";", fixed = TRUE), function(ids) {
  ids <- trimws(ids); ids <- ids[ids != "" & !is.na(ids)]
  s <- cr_of[ids]; s[is.na(s) | s == ""] <- ids[is.na(s) | s == ""]   # unresolved: keep the ID
  paste(s, collapse = ";")
}, "")
n_ids <- sum(lengths(strsplit(M$CRids, ";")))
cat("Cited references:", n_ids, "citations,", length(unique(trimws(unlist(strsplit(M$CRids, ";"))))),
    "distinct works,", length(cr_of), "resolved to author/year/source strings\n")

saveRDS(M, "data/work/M_clean.rds")
cat("Records:", nrow(M), " distinct keywords:", length(unique(unlist(strsplit(M$DE, ";")))), "\n")
cat("Example CR:", substr(strsplit(M$CR[5], ";")[[1]][1], 1, 150), "\n")
