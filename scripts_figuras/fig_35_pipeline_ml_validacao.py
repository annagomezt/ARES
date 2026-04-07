import matplotlib.pyplot as plt

def box(ax, x, y, w, h, text, fs=11):
    r = plt.Rectangle((x, y), w, h, fill=False, linewidth=2)
    ax.add_patch(r)
    ax.text(x+w/2, y+h/2, text, ha="center", va="center", fontsize=fs, wrap=True)

def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2,y2), xytext=(x1,y1), arrowprops=dict(arrowstyle="->", linewidth=2))

plt.figure(figsize=(14,6))
ax = plt.gca()
ax.set_xlim(0,140); ax.set_ylim(0,80); ax.axis("off")

box(ax, 5, 50, 28, 18, "Dataset processado\n(laps_processed.csv)\n+ features")
box(ax, 38, 50, 28, 18, "Split temporal\n(TimeSeriesSplit)\nsem vazamento")
box(ax, 71, 50, 28, 18, "Treino + tuning\nBaseline + RF")
box(ax, 104, 50, 30, 18, "Avaliação\nMAE / RMSE / R²\npor fold")

box(ax, 38, 20, 28, 18, "Resíduos\n(y - y_pred)\nresiduals.csv")
box(ax, 71, 20, 63, 18, "Artefatos versionados\nmodel.pkl, metrics.json,\nmodel_version")

arrow(ax, 33, 59, 38, 59)
arrow(ax, 66, 59, 71, 59)
arrow(ax, 99, 59, 104, 59)
arrow(ax, 119, 50, 52, 38)
arrow(ax, 85, 50, 85, 38)

plt.title("Pipeline de modelagem preditiva no ARES (Cap. 3.5)", fontsize=16, pad=10)
plt.savefig(r"..\figuras_tcc\figura35_pipeline_ml.png", dpi=300, bbox_inches="tight")
plt.close()
print("OK: figura35_pipeline_ml.png")
