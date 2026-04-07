import matplotlib.pyplot as plt

def box(ax, x, y, w, h, text, fontsize=11):
    rect = plt.Rectangle((x, y), w, h, fill=False, linewidth=2)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fontsize, wrap=True)

def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", linewidth=2))

def main():
    plt.figure(figsize=(14, 5))
    ax = plt.gca()
    ax.set_xlim(0, 140)
    ax.set_ylim(0, 60)
    ax.axis("off")

    # caixas
    box(ax, 5, 22, 20, 16, "Ingestão\nDados (API)\nDataset ID")
    box(ax, 30, 22, 20, 16, "Preparação\n(stints,\nfeatures)")
    box(ax, 55, 22, 20, 16, "Predição (ML)\nmodelo vX\nmétricas")
    box(ax, 80, 22, 20, 16, "Simulação\nMonte Carlo\nN + seed")
    box(ax, 105, 22, 20, 16, "Recomendação\nestratégia +\nrisco")
    box(ax, 105, 2, 20, 16, "Logs/Auditoria\nPROV/FAIR\nreexecução")

    # setas principais
    arrow(ax, 25, 30, 30, 30)
    arrow(ax, 50, 30, 55, 30)
    arrow(ax, 75, 30, 80, 30)
    arrow(ax, 100, 30, 105, 30)

    # recomendação -> logs
    arrow(ax, 115, 22, 115, 18)

    plt.title("Pipeline end-to-end do ARES", fontsize=16, pad=10)
    plt.savefig("figura31_pipeline_ares.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("Gerado: figura31_pipeline_ares.png")

if __name__ == "__main__":
    main()