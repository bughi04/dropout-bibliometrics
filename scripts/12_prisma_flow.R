# 12_prisma_flow.R -- PRISMA 2020 flow diagram of the corpus (PRISMA2020 R package).
# Counts come from output/tables/prisma_counts.csv, written by 02_screen.R.
# A bibliometric study analyses metadata, so there is no full-text retrieval: the report
# boxes say "not applicable". Writes output/figures/prisma_flow.{svg,png,html}.
# Needs PRISMA2020 (setup/install_r_extras.R).
suppressMessages({ library(PRISMA2020) })
p <- read.csv("output/tables/prisma_counts.csv")
n <- setNames(p$n, p$stage)

tmpl <- read.csv(system.file("extdata", "PRISMA.csv", package = "PRISMA2020"))
set_n <- function(d, key, value) { d$n[d$data == key & !is.na(d$data)] <- value; d }
na <- "NA"   # no full-text retrieval in a bibliometric study
vals <- list(
  database_results = n[["records_identified_openalex"]],
  database_specific_results = paste0("OpenAlex, ", n[["records_identified_openalex"]]),
  register_results = 0,
  duplicates = n[["duplicates_removed"]],
  excluded_automatic = 0,
  excluded_other = 0,
  records_screened = n[["records_screened"]],
  records_excluded = n[["records_excluded_total"]],
  dbr_sought_reports = na, dbr_notretrieved_reports = na,
  dbr_assessed = na,
  dbr_excluded = "No full-text stage (bibliometric study), NA",
  new_studies = n[["studies_included"]],
  new_reports = n[["studies_included"]],
  total_studies = n[["studies_included"]],
  total_reports = n[["studies_included"]])
tmpl$n <- as.character(tmpl$n)
for (k in names(vals)) tmpl <- set_n(tmpl, k, as.character(vals[[k]]))
# reasons for the 23 title-screening exclusions are shown in the "Records excluded" box text
tmpl$boxtext[tmpl$data == "records_excluded" & !is.na(tmpl$data)] <- paste0(
  "Records excluded at title screening\nnon-English title: ", n[["excluded_non_english_title"]],
  "; off-topic: ", n[["excluded_off_topic"]], "\nschool level only: ",
  n[["excluded_school_level_only"]], "; total")
# the bibliometric corpus is the "studies included" box
tmpl$boxtext[tmpl$data == "new_studies" & !is.na(tmpl$data)] <- "Documents included in the bibliometric analysis"
tmpl$boxtext[tmpl$data == "new_reports" & !is.na(tmpl$data)] <- "Records with full metadata"

d <- PRISMA_data(tmpl)
plot <- PRISMA_flowdiagram(d, interactive = FALSE, previous = FALSE, other = FALSE,
                           detail_databases = TRUE, fontsize = 10, font = "Helvetica",
                           title_colour = "LightSteelBlue", greybox_colour = "Gainsboro")
dir.create("output/figures", showWarnings = FALSE, recursive = TRUE)
PRISMA_save(plot, filename = "output/figures/prisma_flow.svg", filetype = "SVG", overwrite = TRUE)
PRISMA_save(plot, filename = "output/figures/prisma_flow.png", filetype = "PNG", overwrite = TRUE)
cat("PRISMA flow diagram written: output/figures/prisma_flow.{svg,png}\n")
