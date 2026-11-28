"""Gera gráficos de barras do valor total vendido por categoria e por cidade."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

COR_DESTAQUE = "#4C72B0"
COR_SECUNDARIA = "#A7B6C8"
COR_TEXTO = "#222222"
COR_SUBTITULO = "#555555"


def formatar_reais(valor: float, casas_decimais: int = 2) -> str:
    """Formata um número no padrão monetário brasileiro (R$)."""
    formatado = f"{valor:,.{casas_decimais}f}"
    formatado = formatado.replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatado}"


def configurar_estilo() -> None:
    """Aplica estilo limpo e legível ao matplotlib."""
    plt.rcParams.update(
        {
            "figure.figsize": (9, 5.5),
            "figure.dpi": 150,
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 11,
            "axes.edgecolor": "#CCCCCC",
            "xtick.labelsize": 11,
            "ytick.labelsize": 10,
            "text.color": COR_TEXTO,
            "axes.labelcolor": COR_TEXTO,
            "xtick.color": COR_TEXTO,
            "ytick.color": COR_TEXTO,
        }
    )


def criar_grafico_barras(
    serie: pd.Series,
    titulo: str,
    subtitulo: str,
    rotulo_x: str,
    caminho_saida: Path,
    total_geral: float,
) -> None:
    """Cria e salva um gráfico de barras verticais começando em zero."""
    serie_ordenada = serie.sort_values(ascending=False)
    cores = [COR_DESTAQUE] + [COR_SECUNDARIA] * (len(serie_ordenada) - 1)

    fig, ax = plt.subplots()

    barras = ax.bar(
        serie_ordenada.index,
        serie_ordenada.values,
        color=cores,
        width=0.55,
        edgecolor="white",
        linewidth=0.8,
        zorder=3,
    )

    # Eixo Y sempre começando em zero com folga para os rótulos de dados
    valor_maximo = float(serie_ordenada.max())
    ax.set_ylim(0, valor_maximo * 1.22)
    ax.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: formatar_reais(x, casas_decimais=0))
    )

    # Rótulos diretos acima de cada barra (valor em reais + participação percentual)
    deslocamento_y = valor_maximo * 0.025
    for barra, valor in zip(barras, serie_ordenada.values):
        participacao = (float(valor) / total_geral) * 100
        pct_fmt = f"{participacao:.1f}%".replace(".", ",")
        rotulo_valor = f"{formatar_reais(float(valor))}\n({pct_fmt})"
        ax.text(
            barra.get_x() + barra.get_width() / 2,
            barra.get_height() + deslocamento_y,
            rotulo_valor,
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold" if barra is barras[0] else "normal",
            color=COR_TEXTO,
        )

    ax.set_title(titulo, loc="left", pad=26)
    ax.text(
        0,
        1.02,
        subtitulo,
        transform=ax.transAxes,
        fontsize=9.5,
        color=COR_SUBTITULO,
        ha="left",
        va="bottom",
    )

    ax.set_xlabel(rotulo_x, labelpad=10)
    ax.set_ylabel("Valor total vendido (R$)", labelpad=10)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.yaxis.grid(True, linestyle="--", alpha=0.45, color="#CCCCCC", zorder=0)
    ax.xaxis.grid(False)
    ax.set_axisbelow(True)

    rodape = (
        f"Total vendido no período: {formatar_reais(total_geral)} | "
        "Nota: valores referem-se ao valor bruto vendido, não a lucro."
    )
    fig.text(0.01, -0.02, rodape, fontsize=8.5, color=COR_SUBTITULO, ha="left")

    plt.tight_layout()
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho_saida, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    """Lê a base limpa e gera os gráficos em /img."""
    raiz_projeto = Path(__file__).resolve().parents[2]
    caminho_csv = raiz_projeto / "data" / "processed" / "papelaria_limpa.csv"
    pasta_img = raiz_projeto / "img"

    df = pd.read_csv(caminho_csv)
    df["valor_venda"] = pd.to_numeric(df["valor_venda"], errors="raise")

    total_vendas = len(df)
    total_geral = float(df["valor_venda"].sum())
    data_inicio = df["data"].min()
    data_fim = df["data"].max()

    subtitulo = (
        f"Período: {data_inicio} a {data_fim} ({total_vendas} vendas únicas) | "
        "Fonte: data/processed/papelaria_limpa.csv"
    )

    configurar_estilo()

    vendas_por_categoria = df.groupby("categoria")["valor_venda"].sum()
    lider_cat = vendas_por_categoria.idxmax()
    pct_cat = (vendas_por_categoria.max() / total_geral) * 100
    criar_grafico_barras(
        serie=vendas_por_categoria,
        titulo=(
            f"Valor total vendido por categoria: {lider_cat} concentra "
            f"{f'{pct_cat:.1f}%'.replace('.', ',')} das vendas"
        ),
        subtitulo=subtitulo,
        rotulo_x="Categoria",
        caminho_saida=pasta_img / "categorias.png",
        total_geral=total_geral,
    )

    vendas_por_cidade = df.groupby("cidade")["valor_venda"].sum()
    lider_cid = vendas_por_cidade.idxmax()
    pct_cid = (vendas_por_cidade.max() / total_geral) * 100
    criar_grafico_barras(
        serie=vendas_por_cidade,
        titulo=(
            f"Valor total vendido por cidade: {lider_cid} lidera com "
            f"{f'{pct_cid:.1f}%'.replace('.', ',')} das vendas"
        ),
        subtitulo=subtitulo,
        rotulo_x="Cidade",
        caminho_saida=pasta_img / "cidades.png",
        total_geral=total_geral,
    )

    print("Gráficos salvos com sucesso:")
    print(f"- {pasta_img / 'categorias.png'}")
    print(f"- {pasta_img / 'cidades.png'}")


if __name__ == "__main__":
    main()
