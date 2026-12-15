# install_r_extras.R -- R packages that are not on conda-forge (needed only for the website).
#   PRISMA2020 (PRISMA 2020 flow diagram) and its dependency webp.
# Tries CRAN first; if CRAN cannot be reached, installs the same packages from their
# public GitHub repositories. Run once, inside the activated conda environment:
#   Rscript setup/install_r_extras.R
lib <- .libPaths()[1]
have <- function(p) requireNamespace(p, quietly = TRUE)

from_cran <- function(pkgs) {
  ok <- tryCatch({
    install.packages(pkgs, repos = "https://cloud.r-project.org", lib = lib, quiet = TRUE)
    all(vapply(pkgs, have, logical(1)))
  }, error = function(e) FALSE, warning = function(w) FALSE)
  isTRUE(ok)
}

from_github <- function(repo, pkg) {
  dir <- file.path(tempdir(), pkg)
  unlink(dir, recursive = TRUE)
  status <- system2("git", c("clone", "--depth", "1", paste0("https://github.com/", repo), dir))
  if (status != 0) stop("could not clone ", repo)
  install.packages(dir, repos = NULL, type = "source", lib = lib)
}

for (p in c("webp", "PRISMA2020")) {
  if (have(p)) { message(p, " already installed"); next }
  if (from_cran(p)) { message(p, " installed from CRAN"); next }
  message(p, ": CRAN not reachable, installing from GitHub")
  if (p == "webp") from_github("jeroen/webp", "webp")
  if (p == "PRISMA2020") from_github("prisma-flowdiagram/PRISMA2020", "PRISMA2020")
}
stopifnot(have("PRISMA2020"))
message("PRISMA2020 ", as.character(packageVersion("PRISMA2020")), " ready")
