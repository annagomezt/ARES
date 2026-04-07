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

box(ax, 5, 50, 35, 18, "Entradas da decisão\n(p50, p90, média, std)\npor estratégia")
box(ax, 45, 50, 45, 18, "Regra risco–retorno\nscore = p50 + α·(p90 − p50)\nα controla aversão a risco")
box(ax, 95, 50, 40, 18, "Ranking\n(ordena por score)\nTop-k estratégias")

box(ax, 45, 20, 90, 18, "Saídas\nrecommended_strategy + justificativa\n(decision_report.json / final_report.md)")

arrow(ax, 40, 59, 45, 59)
arrow(ax, 90, 59, 95, 59)
arrow(ax, 115, 50, 90, 38)

plt.title("Camada de recomendação do ARES (Cap. 3.7)", fontsize=16, pad=10)
plt.savefig(r"..\figuras_tcc\figura37_decisao_score.png", dpi=300, bbox_inches="tight")
plt.close()
print("OK: figura37_decisao_score.png")
