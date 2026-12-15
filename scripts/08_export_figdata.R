# 08_export_figdata.R -- export the network / map data behind the bibliometrix figures so the
# figures can be redrawn (matplotlib + pgfplots) with readable labels. Clusters are computed with
# the same algorithm bibliometrix uses (Louvain on the normalised association-strength network).
suppressMessages({ library(bibliometrix); library(dplyr); library(igraph); library(Matrix) })
set.seed(2026)
M <- readRDS("data/work/M_clean.rds")
dir.create("output/figdata", showWarnings = FALSE, recursive = TRUE)

# nodes + clusters exactly as bibliometrix's networkPlot() returned them (tables/*_clusters.csv);
# links = raw counts from the bibliometrix network matrix
export_net <- function(Net, cluster_csv, file, min_edge = 1, label_fun = identity) {
  cl <- read.csv(cluster_csv, encoding = "UTF-8")
  rn <- rownames(Net); key <- tolower(gsub(",", "", rn))
  id <- vapply(cl$vertex, function(v) { k <- which(key == v); if (!length(k)) k <- which(startsWith(key, v)); rn[k[1]] }, "")
  deg <- Matrix::diag(Net)[match(id, rn)]
  A <- as.matrix(Net[id, id]); diag(A) <- 0
  nodes <- data.frame(id = id, label = label_fun(id), freq = deg, cluster = cl$cluster, pagerank = cl$pagerank_centrality)
  e <- which(upper.tri(A) & A >= min_edge, arr.ind = TRUE)
  edges <- data.frame(a = id[e[, 1]], b = id[e[, 2]], w = A[e])
  write.csv(nodes, paste0("output/figdata/", file, "_nodes.csv"), row.names = FALSE)
  write.csv(edges, paste0("output/figdata/", file, "_edges.csv"), row.names = FALSE)
  cat(file, ": nodes", nrow(nodes), " unmatched", sum(is.na(id)), " edges", nrow(edges), "\n")
  print(nodes %>% arrange(cluster, desc(freq)) %>% group_by(cluster) %>%
          summarise(top = paste(head(label, 12), collapse = "; "), .groups = "drop") %>% as.data.frame())
}
short_ref <- function(x) {
  m <- regmatches(x, regexec("^(.*?) ([A-Z\\.]{1,4}) ((19|20)[0-9]{2})", x))
  lab <- vapply(seq_along(x), function(i) { z <- m[[i]]
    if (length(z) < 4) return(tools::toTitleCase(tolower(substr(x[i], 1, 18))))
    paste0(tools::toTitleCase(tolower(z[2])), " ", z[4]) }, "")
  ave(lab, lab, FUN = function(v) if (length(v) > 1) paste0(v, letters[seq_along(v)]) else v)
}
NetCo <- biblioNetwork(M, analysis = "co-occurrences", network = "author_keywords", sep = ";")
export_net(NetCo, "output/tables/cooccurrence_clusters.csv", "cooc", min_edge = 2, label_fun = tolower)
NetCC <- biblioNetwork(M, analysis = "co-citation", network = "references", sep = ";")
export_net(NetCC, "output/tables/cocitation_clusters.csv", "cocit", min_edge = 3, label_fun = short_ref)
NetCt <- biblioNetwork(M, analysis = "collaboration", network = "countries", sep = ";")
export_net(NetCt, "output/tables/country_collab_clusters.csv", "country", min_edge = 1,
           label_fun = function(x) sub("Kindom", "Kingdom", tools::toTitleCase(tolower(x))))

# historiograph: top 20 documents by local citations and the citation links among them
H <- readRDS("data/work/hist.rds")
hd <- H$histData %>% arrange(desc(LCS), desc(GCS)) %>% head(20)
lab <- vapply(strsplit(hd$Paper, ","), function(z) { au <- strsplit(trimws(z[1]), " ")[[1]]; sur <- if (length(au) > 1) paste(head(au, -1), collapse = " ") else au; paste0(tools::toTitleCase(tolower(sur)), " ", trimws(z[2])) }, "")
lab <- ave(lab, lab, FUN = function(v) if (length(v) > 1) paste0(v, letters[seq_along(v)]) else v)
nodes <- data.frame(id = M$id_oa[match(hd$Paper, M$SR)], label = lab, year = hd$Year, LCS = hd$LCS, GCS = hd$GCS, title = hd$Title)
nodes$id[is.na(nodes$id)] <- hd$Paper[is.na(nodes$id)]
cr <- strsplit(M$CRids, ";")
ed <- do.call(rbind, lapply(seq_len(nrow(M)), function(i) {
  if (!M$id_oa[i] %in% nodes$id) return(NULL)
  tgt <- intersect(trimws(cr[[i]]), nodes$id)
  if (length(tgt)) data.frame(from = M$id_oa[i], to = tgt) else NULL }))
write.csv(nodes, "output/figdata/hist_nodes.csv", row.names = FALSE)
write.csv(ed, "output/figdata/hist_edges.csv", row.names = FALSE)
cat("historiograph: nodes", nrow(nodes), " edges", nrow(ed), "\n"); print(nodes[, c("label","year","LCS","GCS")])

# coupling map: documents per cluster with local citation score
CM <- readRDS("data/work/coupling.rds")
print(names(CM$data)); print(head(CM$data, 3))
