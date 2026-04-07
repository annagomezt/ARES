import matplotlib.pyplot as plt

def box(ax, x, y, w, h, text, fontsize=11):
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
    plt.figure(figsize=(15, 7))
    ax = plt.gca()
    ax.set_xlim(0, 150)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # --- Entrada (raw)
    box(ax, 5, 72, 28, 18, "Entrada (RAW)\n\nlaps.json\npitstops.json\nmanifest.json", fontsize=11)

    # --- Construção de stints
    box(ax, 40, 72, 28, 18, "Preparação\n\nConverter tempo → s\nConstruir stint\nConstruir lap_in_stint", fontsize=11)

    # --- Política B: 3 etapas
    box(ax, 75, 78, 22, 12, "B1: Pit-in/out\nRemove lap=L e L+1\n(para cada pit)", fontsize=10)
    box(ax, 75, 62, 22, 12, "B2: IQR por stint\nRemove > Q3 + 1.5·IQR", fontsize=10)
    box(ax, 75, 46, 22, 12, "B3: Evento (heurística)\nRemove > med + k·IQR\ncom sequência mínima", fontsize=10)

    # --- Saída (processed)
    box(ax, 110, 72, 35, 18, "Saída (PROCESSED)\n\nlaps_processed.csv\nprocessing_manifest.json", fontsize=11)

    # --- Setas principais
    arrow(ax, 33, 81, 40, 81)   # raw -> preparação
    arrow(ax, 68, 81, 75, 84)   # preparação -> B1
    arrow(ax, 86, 78, 86, 74)   # B1 -> B2
    arrow(ax, 86, 62, 86, 58)   # B2 -> B3
    arrow(ax, 97, 81, 110, 81)  # política -> saída

    # --- Caixa lateral (rastreabilidade)
    box(ax, 40, 15, 105, 20,
        "Rastreabilidade (logging)\n"
        "• registrar dataset_id\n"
        "• contagens (before/after; removidos por categoria)\n"
        "• parâmetros da Política B (k, min_run, janela rolling)\n"
        "• schema final (colunas) para garantir reexecução",
        fontsize=11
    )

    # setas para logs
    arrow(ax, 54, 72, 70, 35)     # preparação -> logs
    arrow(ax, 86, 46, 92, 35)     # política -> logs
    arrow(ax, 127, 72, 120, 35)   # saída -> logs

    plt.title("Política B de limpeza no ARES (pit-in/out + IQR + evento) e geração de artefatos", fontsize=16, pad=12)
    plt.savefig("figura_43_3_politicaB.png", dpi=300, bbox_inches="tight")
    plt.close()

    print("Gerado: figura_43_3_politicaB.png")

if __name__ == "__main__":
    main()
