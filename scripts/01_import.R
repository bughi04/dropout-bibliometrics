# 01_import.R -- OpenAlex JSON (API export) -> bibliometrix data frame
# Usage: Rscript scripts/01_import.R   (run from the project folder)
read_gz <- function(p) paste(readLines(gzfile(p, encoding = "UTF-8"), warn = FALSE, encoding = "UTF-8"), collapse = "\n")
suppressMessages({ library(jsonlite); library(bibliometrix) })

raw <- fromJSON(read_gz("data/raw/openalex_dropout_2015_2024.json.gz"), simplifyVector = FALSE)
works <- raw$results
cat("Records in the OpenAlex export:", length(works), "\n")

# bibliometrix reads OpenAlex API data from an .RData file holding a list of works
dir.create("data/work", showWarnings = FALSE, recursive = TRUE)
dir.create("output/tables", showWarnings = FALSE, recursive = TRUE)
save(works, file = "data/work/works_list.RData")
M <- convert2df(file = "data/work/works_list.RData", dbsource = "openalex_api")
cat("Converted:", nrow(M), "records,", ncol(M), "fields\n")
print(names(M))
saveRDS(M, "data/work/M_raw.rds")

# reference values: records retrieved per publication year (as on the retrieval date)
yr <- table(vapply(works, function(w) as.integer(w$publication_year), 1L))
write.csv(data.frame(year = names(yr), records = as.integer(yr)),
          "output/tables/retrieval_by_year.csv", row.names = FALSE)
cat("Retrieved on", raw$retrieved, ":", length(works), "records\n")
