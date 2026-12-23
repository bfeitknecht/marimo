import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Wave interference")


@app.cell
def _():
    import math

    import marimo as mo

    return math, mo


@app.cell
def _(mo):
    phase = mo.ui.slider(
        0, 360, step=5, value=90, label="Phase shift (°)", show_value=True
    )
    mo.vstack(
        [
            mo.md(
                "# Wave interference\nMove the slider to see two equal waves cancel or reinforce each other."
            ),
            phase,
        ]
    )
    return (phase,)


@app.cell
def _(math, mo, phase):
    _shift = math.radians(phase.value)
    _points = []
    for _x in range(721):
        _angle = math.radians(_x)
        _y = 120 - 50 * (math.sin(_angle) + math.sin(_angle + _shift))
        _points.append(f"{_x},{_y:.2f}")
    mo.Html(f"""
    <svg viewBox="0 0 720 240" width="100%" role="img" aria-label="Sum of the two waves">
      <path d="M0 120H720" stroke="currentColor" opacity=".3"/>
      <polyline points="{" ".join(_points)}" fill="none" stroke="#0d9488" stroke-width="4"/>
    </svg>
    Amplitude: {2 * abs(math.cos(_shift / 2)):.2f}
    """)


if __name__ == "__main__":
    app.run()
