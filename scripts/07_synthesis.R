# 07_synthesis.R -- biblioshiny "SYNTHESIS" menu in code:
#   Conceptual structure (co-occurrence network, thematic map, thematic evolution, factorial analysis)
#   Intellectual structure (co-citation network, historiograph), Social structure (collaboration),
#   Coupling (bibliographic coupling map), plus Trend topics and Reference spectroscopy.
suppressMessages({ library(bibliometrix); library(dplyr); library(ggplot2); library(igraph) })
set.seed(2026)
M <- readRDS("data/work/M_clean.rds")

# Query terms: they occur in almost every record and glue all themes together, so they are
# left out of the thematic map / evolution / factorial analysis (kept in the co-occurrence network).
QUERY_TERMS <- c("STUDENT RETENTION", "STUDENT DROPOUT PREDICTION", "HIGHER EDUCATION",
                 "UNIVERSITY DROPOUT", "SCHOOL DROPOUT", "STUDENT ATTRITION",
                 "UNIVERSITY STUDENTS", "UNDERGRADUATE STUDENTS")
writeLines(QUERY_TERMS, "output/tables/removed_query_terms.txt")

# ---------------- Trend topics (Documents > Words) -------------------------------------
TT <- fieldByYear(M, field = "DE", timespan = c(2015, 2024), min.freq = 5, n.items = 3, graph = FALSE)
write.csv(TT$df, "output/tables/trend_topics.csv", row.names = FALSE)

# ---------------- Conceptual structure: co-occurrence network ---------------------------
NetCo <- biblioNetwork(M, analysis = "co-occurrences", network = "author_keywords", sep = ";")
png("output/figures/bib_cooccurrence.png", width = 2400, height = 1800, res = 240)
netCo <- networkPlot(NetCo, n = 40, Title = "", type = "fruchterman", size.cex = TRUE, size = 12,
                     remove.multiple = FALSE, labelsize = 0.8, cluster = "louvain", edgesize = 4,
                     edges.min = 2, label.cex = TRUE, verbose = TRUE, community.repulsion = 0.05)
dev.off()
write.csv(netCo$cluster_res, "output/tables/cooccurrence_clusters.csv", row.names = FALSE)
print(netCo$cluster_res[, c("vertex", "cluster", "pagerank_centrality")])

# ---------------- Thematic map --------------------------------------------------------
TM <- thematicMap(M, field = "DE", n = 200, minfreq = 4, ngrams = 1, stemming = FALSE,
                  remove.terms = QUERY_TERMS, size = 0.5, n.labels = 3, repel = TRUE, cluster = "louvain")
ggsave("output/figures/bib_thematic_map.png", TM$map, width = 8, height = 6.2, dpi = 220)
clus <- TM$clusters %>% select(any_of(c("name", "freq", "centrality", "density", "rcentrality", "rdensity", "groups", "color")))
write.csv(clus, "output/tables/thematic_map_clusters.csv", row.names = FALSE)
write.csv(TM$words, "output/tables/thematic_map_words.csv", row.names = FALSE)
print(as.data.frame(clus))
print(as.data.frame(TM$words %>% group_by(Cluster_Label) %>% arrange(desc(Occurrences), .by_group = TRUE) %>%
        summarise(n = n(), top = paste(head(Words, 8), collapse = ", "), .groups = "drop")))
saveRDS(TM, "data/work/thematic_map.rds")

# ---------------- Thematic evolution -----------------------------------------------------
TE <- thematicEvolution(M, field = "DE", years = c(2019, 2022), n = 200, minFreq = 3,
                        ngrams = 1, stemming = FALSE, remove.terms = QUERY_TERMS, size = 0.5,
                        n.labels = 2, repel = TRUE, cluster = "louvain")
saveRDS(TE, "data/work/thematic_evolution.rds")
for (i in seq_along(TE$TM)) {
  ggsave(sprintf("output/figures/bib_thematic_map_period%d.png", i), TE$TM[[i]]$map, width = 7, height = 5.5, dpi = 200)
  cl <- TE$TM[[i]]$clusters %>% select(any_of(c("name", "freq", "centrality", "density", "rcentrality", "rdensity")))
  write.csv(cl, sprintf("output/tables/thematic_evolution_period%d.csv", i), row.names = FALSE)
  w <- TE$TM[[i]]$words %>% group_by(Cluster_Label) %>% arrange(desc(Occurrences), .by_group = TRUE) %>%
    summarise(top = paste(head(Words, 6), collapse = ", "), .groups = "drop")
  write.csv(w, sprintf("output/tables/thematic_evolution_period%d_words.csv", i), row.names = FALSE)
  cat("---- period", i, "\n"); print(as.data.frame(left_join(cl, w, by = c("name" = "Cluster_Label"))))
}
nodes <- TE$Nodes %>% select(any_of(c("id", "name", "group", "slice", "freq")))
edges <- TE$Edges %>% select(any_of(c("from", "to", "Inclusion", "Inc_Weighted", "Stability")))
write.csv(nodes, "output/tables/thematic_evolution_nodes.csv", row.names = FALSE)
write.csv(edges, "output/tables/thematic_evolution_edges.csv", row.names = FALSE)
print(as.data.frame(nodes)); print(as.data.frame(edges))

# ---------------- Factorial analysis (MCA) ----------------------------------------------
Mf <- M
Mf$DE <- vapply(strsplit(Mf$DE, ";"), function(x) paste(setdiff(trimws(x), QUERY_TERMS), collapse = ";"), "")
CS <- conceptualStructure(Mf, field = "DE", method = "MCA", minDegree = 10, clust = 4,
                          k.max = 6, stemming = FALSE, labelsize = 8, documents = 10, graph = FALSE)
ggsave("output/figures/bib_factorial_map.png", CS$graph_terms, width = 8, height = 6.2, dpi = 220)
fa <- CS$km.res$data.clust
fa <- data.frame(term = rownames(fa), Dim1 = fa[, 1], Dim2 = fa[, 2], clust = fa$clust)
write.csv(fa, "output/tables/factorial_terms.csv", row.names = FALSE)
print(fa[order(fa$clust, fa$Dim1), ], row.names = FALSE)
cat("MCA inertia (%):", round(CS$res$eig[1:2, 2], 2), "\n")

# ---------------- Intellectual structure: co-citation network -----------------------------
NetCC <- biblioNetwork(M, analysis = "co-citation", network = "references", sep = ";")
png("output/figures/bib_cocitation.png", width = 2400, height = 1800, res = 240)
netCC <- networkPlot(NetCC, n = 30, Title = "", type = "fruchterman", size.cex = TRUE, size = 12,
                     remove.multiple = FALSE, labelsize = 0.7, cluster = "louvain", edgesize = 3,
                     edges.min = 3, label.cex = TRUE, verbose = TRUE)
dev.off()
write.csv(netCC$cluster_res, "output/tables/cocitation_clusters.csv", row.names = FALSE)

# ---------------- Historiograph ----------------------------------------------------------
H <- histNetwork(M, min.citations = 1, sep = ";", verbose = FALSE)
hp <- histPlot(H, n = 20, size = 4, labelsize = 3, verbose = FALSE)
ggsave("output/figures/bib_historiograph.png", hp$g, width = 10, height = 6, dpi = 220)
write.csv(H$histData %>% arrange(desc(LCS)) %>% head(25), "output/tables/historiograph_top.csv", row.names = FALSE)
saveRDS(H, "data/work/hist.rds")

# ---------------- Social structure (OpenAlex already gives clean country names in AU_CO) ----
NetCt <- biblioNetwork(M, analysis = "collaboration", network = "countries", sep = ";")
cc <- as.matrix(NetCt); diag(cc) <- 0
ed <- which(upper.tri(cc) & cc > 0, arr.ind = TRUE)
pairs <- data.frame(a = rownames(cc)[ed[, 1]], b = colnames(cc)[ed[, 2]], n = cc[ed]) %>% arrange(desc(n))
write.csv(pairs, "output/tables/country_collab_pairs.csv", row.names = FALSE)
print(head(pairs, 15))
png("output/figures/bib_country_collab.png", width = 2400, height = 1800, res = 240)
netCt <- networkPlot(NetCt, n = 35, Title = "", type = "fruchterman", size.cex = TRUE, size = 12,
                     remove.multiple = FALSE, labelsize = 0.8, cluster = "louvain", edgesize = 4,
                     edges.min = 1, label.cex = TRUE, verbose = TRUE, remove.isolates = TRUE)
dev.off()
write.csv(netCt$cluster_res, "output/tables/country_collab_clusters.csv", row.names = FALSE)
print(netCt$cluster_res[, c("vertex", "cluster")])
NetAu <- biblioNetwork(M, analysis = "collaboration", network = "authors", sep = ";")
g <- graph_from_adjacency_matrix(as.matrix(NetAu) > 0, mode = "undirected", diag = FALSE)
comp <- components(g)
cat("Author network: components =", comp$no, " largest =", max(comp$csize),
    " isolated authors =", sum(comp$csize == 1), "\n")
big <- names(comp$membership)[comp$membership %in% order(-comp$csize)[1:3]]
cat("Three largest author groups:\n"); for (k in order(-comp$csize)[1:3])
  cat(" -", comp$csize[k], ":", paste(head(names(comp$membership)[comp$membership == k], 12), collapse = ", "), "\n")

# ---------------- Coupling: bibliographic coupling of documents ---------------------------
CM <- couplingMap(M, analysis = "documents", field = "CR", n = 300, impact.measure = "local",
                  minfreq = 2, size = 0.5, label.term = "DE", n.labels = 2, repel = TRUE,
                  cluster = "louvain")
ggsave("output/figures/bib_coupling_map.png", CM$map, width = 8, height = 6.2, dpi = 220)
write.csv(CM$clusters %>% mutate(across(where(is.character), ~ gsub("\n", " | ", .x))),
          "output/tables/coupling_clusters.csv", row.names = FALSE)
write.csv(CM$data, "output/tables/coupling_documents.csv", row.names = FALSE)
print(as.data.frame(CM$clusters %>% select(any_of(c("group", "freq", "centrality", "impact", "label"))) %>%
        mutate(label = gsub("\n", " | ", label))))
saveRDS(CM, "data/work/coupling.rds")

# ---------------- Reference publication year spectroscopy ---------------------------------
R <- rpys(M, sep = ";", timespan = c(1960, 2024), graph = FALSE)
write.csv(R$rpysTable, "output/tables/rpys.csv", row.names = FALSE)
print(R$rpysTable %>% arrange(desc(diffMedian)) %>% head(8))
