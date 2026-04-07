import matplotlib.pyplot as plt

def box(ax, x, y, w, h, text, fontsize=10):
    rect = plt.Rectangle((x, y), w, h, fill=False, linewidth=2)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fontsize, wrap=True)

def arrow(ax, x1, y1, x2, y2):
    ax.annotate(
        "",
        xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="->", linewidth=2)
    )

def main():
    # canvas maior
    plt.figure(figsize=(14, 8))
    ax = plt.gca()
    ax.set_xlim(0, 140)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # -----------------------------
    # Linha 1 (dados -> ML)
    # -----------------------------
    box(ax, 5, 70, 28, 18, "Dados\n(Fonte + período)\nDataset ID", fontsize=11)
    box(ax, 38, 70, 28, 18, "Pré-processamento\n(filtros/limpeza)\nPipeline vX", fontsize=11)
    box(ax, 71, 70, 28, 18, "Features\n(stint, lap_in_stint)\nSchema vX", fontsize=11)
    box(ax, 104, 70, 30, 18, "Modelo ML\n(hiperparâmetros)\nMAE/RMSE/R²\nModel vX", fontsize=11)

    arrow(ax, 33, 79, 38, 79)
    arrow(ax, 66, 79, 71, 79)
    arrow(ax, 99, 79, 104, 79)

    # -----------------------------
    # Linha 2 (simulação -> decisão)
    # -----------------------------
    box(ax, 38, 40, 28, 18, "Simulação Monte Carlo\n(N + seed)\nParams/Dist.\nSim vX", fontsize=11)
    box(ax, 71, 40, 28, 18, "Métricas de risco\np50/p90\nP[objetivo]\nP[ganho]", fontsize=11)
    box(ax, 104, 40, 30, 18, "Recomendação\n(estratégia)\nJustificativa\nDecision vX", fontsize=11)

    arrow(ax, 66, 49, 71, 49)
    arrow(ax, 99, 49, 104, 49)

    # ML -> Simulação
    arrow(ax, 119, 70, 52, 58)

    # -----------------------------
    # Linha 3 (auditoria)
    # -----------------------------
    box(ax, 55, 10, 50, 18,
        "Auditoria e Reprodução\nLogs + proveniência (W3C PROV)\nBoas práticas FAIR\nReexecução idêntica",
        fontsize=11
    )

    # Simulação -> Auditoria / Decisão -> Auditoria
    arrow(ax, 52, 40, 70, 28)
    arrow(ax, 119, 40, 90, 28)

    plt.title("Cadeia de rastreabilidade no ARES (dados → modelos → decisão)", fontsize=18, pad=14)
    plt.savefig("figura27_rastreabilidade_ares_v2.png", dpi=300, bbox_inches="tight")
    plt.close()

    print("Gerado: figura27_rastreabilidade_ares_v2.png")

if __name__ == "__main__":
    main()