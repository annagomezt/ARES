import matplotlib.pyplot as plt

def box(ax, x, y, w, h, text, fontsize=11):
    rect = plt.Rectangle((x, y), w, h, fill=False, linewidth=2)
    ax.add_patch(rect)
    ax.text(
        x + w/2, y + h/2, text,
        ha="center", va="center",
        fontsize=fontsize, wrap=True
    )

def arrow(ax, x1, y1, x2, y2):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="->", linewidth=2)
    )

def main():
    # Canvas maior (evita aperto)
    plt.figure(figsize=(12, 7))
    ax = plt.gca()
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # Linha 1
    box(ax, 5, 72, 30, 18, "Coleta de dados\n(API compatível com Ergast / logs)")
    box(ax, 45, 72, 30, 18, "Pré-processamento\n(limpeza, joins,\nvalidação)")
    box(ax, 85, 72, 30, 18, "Engenharia de atributos\n(stint, lap_in_stint,\nfeatures derivadas)")

    # Linha 2
    box(ax, 5, 42, 30, 18, "Treinamento\n(baseline e avançados)")
    box(ax, 45, 42, 30, 18, "Validação\n(MAE, RMSE, R²)\nsem vazamento temporal")
    box(ax, 85, 42, 30, 18, "Inferência\n(previsão de ritmo)\n+ incerteza")

    # Linha 3
    box(ax, 45, 12, 30, 18, "Integração no ARES\n(Simulação Monte Carlo\n+ recomendação)")

    # Setas linha 1
    arrow(ax, 35, 81, 45, 81)
    arrow(ax, 75, 81, 85, 81)

    # Setas para baixo
    arrow(ax, 20, 72, 20, 60)
    arrow(ax, 60, 72, 60, 60)
    arrow(ax, 100, 72, 100, 60)

    # Setas linha 2
    arrow(ax, 35, 51, 45, 51)
    arrow(ax, 75, 51, 85, 51)

    # Setas para integração
    arrow(ax, 60, 42, 60, 30)
    arrow(ax, 100, 42, 75, 21)

    # Título (você pode até remover e deixar só a legenda ABNT)
    plt.title("Pipeline de modelagem preditiva (ML) no ARES", pad=10)

    plt.savefig("figura26_pipeline_ml_ares.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("Gerado: figura26_pipeline_ml_ares.png")

if __name__ == "__main__":
    main()