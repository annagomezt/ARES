import matplotlib.pyplot as plt

def box(ax, x, y, w, h, text, fontsize=11):
    rect = plt.Rectangle((x, y), w, h, fill=False, linewidth=2)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fontsize, wrap=True)

def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", linewidth=2))

def main():
    plt.figure(figsize=(14, 6))
    ax = plt.gca()
    ax.set_xlim(0, 140)
    ax.set_ylim(0, 80)
    ax.axis("off")

    # Fonte + endpoints
    box(ax, 5, 50, 30, 18, "Fonte de dados\njolpica-f1 (Ergast-compatible)\nHTTPS")
    box(ax, 40, 55, 25, 12, "Endpoint laps\n/season/round/\ndrivers/{id}/laps")
    box(ax, 40, 40, 25, 12, "Endpoint pitstops\n/season/round/\ndrivers/{id}/pitstops")

    # parâmetros
    box(ax, 70, 50, 28, 18, "Parâmetros de extração\nseason, round, driver_id\n+ data/hora")

    # armazenamento
    box(ax, 103, 55, 30, 12, "Raw storage\nJSON/CSV\n(raw)")
    box(ax, 103, 40, 30, 12, "Dataset versionado\n(dataset_id)\nmanifest")

    # setas
    arrow(ax, 35, 59, 40, 61)
    arrow(ax, 35, 59, 40, 46)
    arrow(ax, 65, 59, 70, 59)
    arrow(ax, 98, 59, 103, 61)
    arrow(ax, 98, 59, 103, 46)

    # Manifest (o “segredo” do profissional)
    box(ax, 70, 18, 63, 18,
        "Manifest / Log de coleta\n(dataset_id, fonte, endpoints, parâmetros,\ncarimbo de tempo, checks)\n→ garante reprodutibilidade",
        fontsize=11
    )
    arrow(ax, 118, 40, 102, 28)
    arrow(ax, 118, 55, 118, 36)

    plt.title("Protocolo de coleta e versionamento de dados no ARES (dataset_id)", fontsize=16, pad=10)
    plt.savefig("figura33_protocolo_coleta_ares.png", dpi=300, bbox_inches="tight")
    plt.close()
    print("Gerado: figura33_protocolo_coleta_ares.png")

if __name__ == "__main__":
    main()