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

box(ax, 5, 50, 26, 18, "Dados brutos\n(laps.json, pitstops.json)\n+ dataset_id")
box(ax, 36, 50, 26, 18, "Parsing + conversão\nmm:ss.xxx → segundos")
box(ax, 67, 50, 26, 18, "Stints\n(stint, lap_in_stint)")
box(ax, 98, 50, 36, 18, "Limpeza (Política B)\nPit-in/out + IQR + evento")

box(ax, 36, 20, 26, 18, "Features\n(rolling, delta,\nnormalização)")
box(ax, 67, 20, 67, 18, "Saídas\nlaps_processed.csv\nprocessing_manifest.json\n(schema + contagens)")

arrow(ax, 31, 59, 36, 59)
arrow(ax, 62, 59, 67, 59)
arrow(ax, 93, 59, 98, 59)
arrow(ax, 49, 50, 49, 38)
arrow(ax, 62, 29, 67, 29)

plt.title("Pipeline de preparação de dados no ARES (Cap. 3.4)", fontsize=16, pad=10)
plt.savefig(r"..\figuras_tcc\figura34_pipeline_preparacao.png", dpi=300, bbox_inches="tight")
plt.close()
print("OK: figura34_pipeline_preparacao.png")
