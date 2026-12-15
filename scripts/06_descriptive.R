# 06_descriptive.R -- biblioshiny "Overview", "Sources", "Authors", "Documents" in code
suppressMessages({ library(bibliometrix); library(dplyr); library(ggplot2) })
M <- readRDS("data/work/M_clean.rds")
dir.create("output/tables", showWarnings = FALSE, recursive = TRUE); dir.create("output/figures", showWarnings = FALSE, recursive = TRUE)
out <- list()

# ---- Overview: main information -------------------------------------------------------
res <- biblioAnalysis(M, sep = ";")
S <- summary(res, k = 20, pause = FALSE, verbose = FALSE)
mi <- S$MainInformationDF
write.csv(mi, "output/tables/main_information.csv", row.names = FALSE)
write.csv(S$AnnualProduction, "output/tables/annual_production.csv", row.names = FALSE)
write.csv(S$MostCitedPapers, "output/tables/most_global_cited.csv", row.names = FALSE)
print(mi)

# average citations per year of publication
acy <- M %>% group_by(PY) %>% summarise(n = n(), MeanTCperArt = mean(TC), .groups = "drop") %>%
  mutate(CitableYears = 2026 - PY, MeanTCperYear = MeanTCperArt / CitableYears)
write.csv(acy, "output/tables/avg_citations_per_year.csv", row.names = FALSE)

# ---- Sources ------------------------------------------------------------------------
write.csv(S$MostRelSources, "output/tables/most_relevant_sources.csv", row.names = FALSE)
BR <- bradford(M)
zones <- BR$table
write.csv(zones, "output/tables/bradford.csv", row.names = FALSE)
print(table(zones$Zone))
print(head(zones, 12))
ggsave("output/figures/bib_bradford.png", BR$graph, width = 7, height = 4.5, dpi = 200)

Hs <- Hindex(M, field = "source", sep = ";", years = Inf)$H
write.csv(Hs, "output/tables/source_local_impact.csv", row.names = FALSE)
print(head(Hs[order(-Hs$h_index, -Hs$TC), ], 10))

# ---- Authors -------------------------------------------------------------------------
write.csv(S$MostProdAuthors, "output/tables/most_relevant_authors.csv", row.names = FALSE)
L <- lotka(M)
write.csv(L$AuthorProd, "output/tables/lotka.csv", row.names = FALSE)
cat("Lotka beta:", L$Beta, " C:", L$C, " R2:", L$R2, " p (KS vs theoretical):", L$p.value, "\n")
print(head(L$AuthorProd, 6))
Ha <- Hindex(M, field = "author", sep = ";", years = Inf)$H
write.csv(Ha, "output/tables/author_local_impact.csv", row.names = FALSE)
print(head(Ha[order(-Ha$h_index, -Ha$TC), ], 10))
apt <- authorProdOverTime(M, k = 10, graph = FALSE)
write.csv(apt$dfAU, "output/tables/author_prod_over_time.csv", row.names = FALSE)

# affiliations (cleaned AU_UN), countries
aff <- data.frame(AFF = trimws(unlist(strsplit(M$AU_UN, ";"))))
aff <- aff %>% filter(AFF != "", AFF != "NA") %>% count(AFF, sort = TRUE)
write.csv(aff, "output/tables/most_relevant_affiliations.csv", row.names = FALSE)
print(head(aff, 10))
write.csv(S$MostProdCountries, "output/tables/corresponding_author_countries.csv", row.names = FALSE)
print(head(S$MostProdCountries, 10))
write.csv(S$TCperCountries, "output/tables/most_cited_countries.csv", row.names = FALSE)

# ---- Documents -----------------------------------------------------------------------
LC <- localCitations(M, fast.search = FALSE, sep = ";")
write.csv(LC$Papers, "output/tables/most_local_cited_documents.csv", row.names = FALSE)
print(head(LC$Papers, 10))
CRf <- citations(M, field = "article", sep = ";")
mlcr <- data.frame(CR = names(CRf$Cited), n = as.numeric(CRf$Cited))
write.csv(mlcr, "output/tables/most_local_cited_references.csv", row.names = FALSE)
print(head(mlcr, 15))

saveRDS(list(res = res, S = S), "data/work/descriptive.rds")
