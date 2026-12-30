# Distance between the two cell centres in the TiSim run of the test with built-in contact models.
# Reads the run that is compared with the other tools (Table 1 and Figure 3G of the manuscript).
# Run from Tisim/mechanics_pushing/results/ with:  Rscript arnau_cellpushing.R
d <- read.csv("../mechanics_pushing.csv", check.names = FALSE)
time <- d[["time (min)"]]
dis <- d[["distance (um)"]]

jpeg("pushing.jpeg", width = 630, height = 586, quality = 95)
par(mar = c(4, 5, 4, 0.5), xpd = TRUE)
plot(time, dis, type = "n",
xlim = c(0, 10), ylim = c(0, 30),
xlab = "Minutes", ylab = expression("Cell distance (" ~ mu ~ "m)"),
cex.lab = 1.8, cex.axis = 2)
lines(time, dis, col = "red", lwd = 3)
dev.off()
