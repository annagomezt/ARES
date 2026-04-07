import numpy as np
import matplotlib.pyplot as plt

# -----------------------------
# FIGURA 2.5 — MONTE CARLO
# -----------------------------
# Modelo propositalmente simples (didático):
# - Tempo total = base + (degradação por stint) + pit_loss + ruído + evento(SC)
# - Compara duas estratégias: A (agressiva) e B (conservadora)
#
# Saídas: histograma e boxplot (PNG 300 dpi)
# -----------------------------

def simulate_strategy(
    n=20000,
    base_time=5400.0,           # ~90 min em segundos (ordem de grandeza)
    pit_loss_mean=21.5,         # perda média por pit
    pit_loss_std=1.2,
    deg_mean=18.0,              # custo médio de degradação acumulada
    deg_std=6.0,
    noise_std=7.0,              # variabilidade geral (tráfego, micro-eventos)
    sc_prob=0.18,               # probabilidade de evento tipo SC/VSC impactar estratégia
    sc_effect_mean=-8.0,        # SC pode "ajudar" (reduz tempo relativo / custo)
    sc_effect_std=6.0,
    pits=1,
    seed=42
):
    rng = np.random.default_rng(seed)
    pit_loss = rng.normal(pit_loss_mean, pit_loss_std, size=n) * pits
    degradation = rng.normal(deg_mean, deg_std, size=n)
    noise = rng.normal(0.0, noise_std, size=n)
    sc_event = rng.random(n) < sc_prob
    sc_effect = rng.normal(sc_effect_mean, sc_effect_std, size=n) * sc_event

    total = base_time + pit_loss + degradation + noise + sc_effect
    return total

def main():
    N = 20000

    # Estratégia A: agressiva (mais rápida em média, mais variância)
    A = simulate_strategy(
        n=N,
        pit_loss_mean=21.2, pit_loss_std=1.6,
        deg_mean=16.0, deg_std=7.5,
        noise_std=8.5,
        sc_prob=0.20, sc_effect_mean=-10.0, sc_effect_std=7.0,
        pits=2,   # ex.: 2 paradas
        seed=1
    )

    # Estratégia B: conservadora (um pouco mais lenta, mais estável)
    B = simulate_strategy(
        n=N,
        pit_loss_mean=21.5, pit_loss_std=1.0,
        deg_mean=19.0, deg_std=4.5,
        noise_std=6.0,
        sc_prob=0.16, sc_effect_mean=-6.0, sc_effect_std=5.0,
        pits=1,  # ex.: 1 parada
        seed=2
    )

    # --- Histograma comparativo
    plt.figure()
    plt.hist(A, bins=60, alpha=0.55, label="Estratégia A (agressiva)")
    plt.hist(B, bins=60, alpha=0.55, label="Estratégia B (conservadora)")
    plt.xlabel("Tempo total simulado (s)")
    plt.ylabel("Frequência")
    plt.title("Monte Carlo: distribuição do tempo total por estratégia (exemplo)")
    plt.grid(True, linewidth=0.5)
    plt.legend()
    plt.savefig("figura25_montecarlo_hist.png", dpi=300, bbox_inches="tight")
    plt.close()

    # --- Boxplot comparativo (ótimo para risco)
    plt.figure()
    plt.boxplot([A, B], labels=["Estratégia A", "Estratégia B"], showmeans=True)
    plt.ylabel("Tempo total simulado (s)")
    plt.title("Monte Carlo: comparação de risco (boxplot)")
    plt.grid(True, linewidth=0.5)
    plt.savefig("figura25_montecarlo_box.png", dpi=300, bbox_inches="tight")
    plt.close()

    # imprimir resumo numérico (ajuda no texto do TCC)
    def summary(x):
        return {
            "mean": float(np.mean(x)),
            "std": float(np.std(x)),
            "p50": float(np.quantile(x, 0.50)),
            "p90": float(np.quantile(x, 0.90)),
        }

    print("Resumo Estratégia A:", summary(A))
    print("Resumo Estratégia B:", summary(B))
    print("Gerados: figura25_montecarlo_hist.png e figura25_montecarlo_box.png")

if __name__ == "__main__":
    main()