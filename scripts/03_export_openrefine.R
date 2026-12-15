# 03_export_openrefine.R -- one long table per field to clean in OpenRefine
# (one row per value occurrence, with the record it belongs to)
read_gz <- function(p) paste(readLines(gzfile(p, encoding = "UTF-8"), warn = FALSE, encoding = "UTF-8"), collapse = "\n")
suppressMessages({ library(jsonlite) })
M <- readRDS("data/work/M_screened.rds")
dir.create("openrefine/input", showWarnings = FALSE, recursive = TRUE)

long <- function(field, sep = ";") {
  v <- strsplit(as.character(M[[field]]), sep, fixed = TRUE)
  d <- data.frame(record_id = rep(M$id_oa, lengths(v)), value = trimws(unlist(v)))
  d[!is.na(d$value) & d$value != "" & d$value != "NA", ]
}
write.csv(long("DE"), "openrefine/input/keywords.csv", row.names = FALSE, fileEncoding = "UTF-8")
write.csv(long("C1"), "openrefine/input/affiliations.csv", row.names = FALSE, fileEncoding = "UTF-8")
so <- data.frame(record_id = M$id_oa, value = trimws(M$SO))
write.csv(so[!is.na(so$value) & so$value != "", ], "openrefine/input/sources.csv",
          row.names = FALSE, fileEncoding = "UTF-8")

# Authors: OpenAlex display name + the short form bibliometrix built (AU), by position
raw <- fromJSON(read_gz("data/raw/openalex_dropout_2015_2024.json.gz"), simplifyVector = FALSE)$results
ids <- sub("https://openalex.org/", "", vapply(raw, function(w) w$id, ""))
rows <- list()
for (k in seq_len(nrow(M))) {
  w  <- raw[[match(M$id_oa[k], ids)]]
  dn <- vapply(w$authorships, function(a) if (is.null(a$author$display_name)) "" else a$author$display_name, "")
  if (length(dn) == 0) next
  au <- strsplit(M$AU[k], ";", fixed = TRUE)[[1]]
  if (length(au) != length(dn)) au <- rep(NA_character_, length(dn))   # keep alignment honest
  rows[[k]] <- data.frame(record_id = M$id_oa[k], position = seq_along(dn), value = dn, au_form = au)
}
au <- do.call(rbind, rows)
write.csv(au[au$value != "", ], "openrefine/input/authors.csv", row.names = FALSE, fileEncoding = "UTF-8")
cat("authors rows:", nrow(au), " misaligned records:", sum(is.na(au$au_form)), "\n")
