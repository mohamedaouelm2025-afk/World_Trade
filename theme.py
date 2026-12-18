"""Neutral colour helpers for Plotly charts."""

# Muted greys / stone tones: readable on both light and dark backgrounds.
NEUTRAL_SEQ = [
    "#4b5563", "#9ca3af", "#78716c", "#d1d5db",
    "#1f2937", "#a8a29e", "#6b7280", "#57534e",
]
BAR = "#6b7280"


def style(fig, *, legend: bool = False):
    """Transparent background, light grid, no colour accents."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=legend,
        margin=dict(l=10, r=10, t=50, b=10),
    )
    fig.update_xaxes(gridcolor="rgba(128,128,128,.18)", zerolinecolor="rgba(128,128,128,.3)")
    fig.update_yaxes(gridcolor="rgba(128,128,128,.18)", zerolinecolor="rgba(128,128,128,.3)")
    return fig
