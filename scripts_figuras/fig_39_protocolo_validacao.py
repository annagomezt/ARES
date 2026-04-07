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

box(ax, 5, 50, 24, 18, "Caso de teste\n(season/round/driver)")
box(ax, 33, 50, 24, 18, "Ingestão\n(dataset_id)")
box(ax, 61, 50, 24, 18, "Processamento\n(Política B)")
box(ax, 89, 50, 24, 18, "ML\n(model_version\n+ resíduos)")
box(ax, 117, 50, 18, 18, "MC\n(sim_version)")

box(ax, 45, 20, 90, 18, "Avaliação e evidências\nMAE/RMSE/R² + mc_box/mc_hist\nranking + decisão (decision_id)\nfinal_report.md/json")

arrow(ax, 29, 59, 33, 59)
arrow(ax, 57, 59, 61, 59)
arrow(ax, 85, 59, 89, 59)
arrow(ax, 113, 59, 117, 59)
arrow(ax, 126, 50, 95, 38)

plt.title("Protocolo de validação do ARES (Cap. 3.9)", fontsize=16, pad=10)
plt.savefig(r"..\figuras_tcc\figura39_protocolo_validacao.png", dpi=300, bbox_inches="tight")
plt.close()
print("OK: figura39_protocolo_validacao.png")
