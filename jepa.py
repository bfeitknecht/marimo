# /// script
# [tool.marimo.display]
# theme = "system"
# ///

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="JEPA · What happens next?")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _(mo):
    mo.md("""
    # JEPA · What happens next?

    A ball rolls across a screen. You can probably guess where it will
    be in the next frame. Can you also guess the pattern on its surface?

    **JEPA** stands for **Joint Embedding Predictive Architecture**.
    The idea is to predict a description of what’s missing. A model can
    get the motion right even when the exact pixels are hard to predict.

    ## 1. Make a prediction

    The ball moves at a constant speed. Each grid is one frame.
    Count how far the centre moves from the first frame to the second.
    """)


@app.cell
def _(mo):
    guess = mo.ui.slider(
        3, 7, value=5, show_value=True, full_width=True, label="Predicted column"
    )
    reveal = mo.ui.switch(label="Reveal the third frame")
    mo.vstack([guess, reveal])
    return guess, reveal


@app.cell
def _():
    def frame(x, texture):
        # Two shades of the same ball. Zero marks the background.
        return [
            [
                1 + (i + j + texture) % 2 if (i - x) ** 2 + (j - 3) ** 2 <= 4 else 0
                for i in range(1, 10)
            ]
            for j in range(1, 6)
        ]

    def centre(image):
        columns = [i for row in image for i, pixel in enumerate(row, start=1) if pixel]
        return sum(columns) / len(columns)

    def tile(image, label, outline=None):
        colours = ("#34425a", "#36d7c1", "#087d7a")
        pixels = "".join(
            f'<rect x="{i * 12}" y="{j * 12}" width="11" height="11" '
            f'rx="1.5" fill="{colours[pixel]}"/>'
            for j, row in enumerate(image)
            for i, pixel in enumerate(row)
        )
        marker = ""
        if outline is not None:
            marker = (
                f'<circle cx="{outline * 12 - 6.5}" cy="29.5" r="28" '
                'stroke="#ffd166" stroke-width="2" stroke-dasharray="4 2" fill="none"/>'
            )
        ticks = "".join(
            f'<text x="{i * 12 - 6.5}" y="70">{i}</text>' for i in range(1, 10)
        )
        return f"""
        <svg viewBox="-1 -1 109 89" width="100%" role="img" aria-label="{label}"
             text-anchor="middle" font-family="system-ui" fill="currentColor">
          {pixels}{marker}
          <g font-size="8">{ticks}</g>
          <text x="53.5" y="84" font-size="10" font-weight="600">{label}</text>
        </svg>"""

    return centre, frame, tile


@app.cell
def _(centre, frame):
    first, second, target = frame(3, 0), frame(5, 0), frame(7, 1)
    prediction = centre(second) + (centre(second) - centre(first))
    return first, prediction, second, target


@app.cell
def _(centre, first, guess, mo, prediction, reveal, second, target, tile):
    _third = target if reveal.value else [[0] * 9 for _ in range(5)]
    _label = "Actual" if reveal.value else "Hidden"
    _tiles = (
        tile(first, "Frame 1")
        + tile(second, "Frame 2")
        + tile(_third, _label, guess.value)
    )
    _error = abs(guess.value - centre(target))
    _answer = (
        f"**Your error: {_error:g} {'column' if _error == 1 else 'columns'}.** "
        f"The centre moved from 3 to 5, so the same step takes it to **{prediction:g}**. "
        "Look closely: the light and dark squares swapped places."
        if reveal.value
        else "The gold ring marks your guess. Move it, then reveal the answer."
    )
    mo.vstack(
        [
            mo.Html(
                f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:2%">{_tiles}</div>'
            ),
            mo.md(_answer),
        ]
    )


@app.cell
def _(mo):
    mo.md("""
    ## 2. What counts as a mistake?

    Imagine two judges. One compares every pixel. The other compares
    only the ball’s centre. That single number is our **embedding**:
    a compact description of a frame.

    Both judges see the same prediction. We move the ball one more step
    and copy its texture. Try changing the texture, then move the ball.
    """)


@app.cell
def _(mo):
    flip = mo.ui.switch(value=True, label="Swap the target’s colours")
    shift = mo.ui.slider(
        -4, 0, value=0, show_value=True, full_width=True, label="Target shift (columns)"
    )
    mo.vstack([flip, shift])
    return flip, shift


@app.cell
def _(centre, flip, frame, mo, prediction, shift, tile):
    _predicted = frame(int(prediction), 0)
    _actual = frame(7 + shift.value, int(flip.value))
    _changed = sum(
        a != b for ra, rb in zip(_predicted, _actual) for a, b in zip(ra, rb)
    )
    _distance = abs(prediction - centre(_actual))
    _lesson = (
        "Both judges agree. The prediction matches exactly."
        if not _changed
        else "The texture changed, but the ball is in the right place."
        if not _distance
        else "The ball moved. The position embedding catches this change too."
    )
    mo.vstack(
        [
            mo.Html(f"""
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:4%;max-width:480px;margin:auto">
          {tile(_predicted, "Prediction")}{tile(_actual, "Target")}
        </div>"""),
            mo.md(f"""
        **Pixel error:** {_changed} of 45 pixels differ.

        **Embedding error:** {_distance:g} {"column" if _distance == 1 else "columns"}.

        {_lesson}
        """),
        ]
    )


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Who chooses the description?

    We chose the centre by hand. That works for tracking a ball. It would
    fail if the task were to identify the ball by its pattern.

    In a real JEPA, neural networks **learn** the description. Here’s how
    **I-JEPA** learns from a still image:

    1. **Hide** several regions of a photo. A context encoder turns the
       visible patches into vectors, or lists of numbers.
    2. **Predict** a vector for each hidden patch. The predictor gets the
       visible vectors and the positions of the missing patches.
    3. **Compare** against a target encoder. It sees the full photo.
       We keep its vectors at the hidden positions as the training targets.

    The prediction and the target live in the same space. That’s what
    **joint embedding** means. The loss measures the gap between them:

    $$\underbrace{P(E(x_{\rm visible}),\,i)}_{\text{prediction for patch }i}
    \quad\longleftrightarrow\quad
    \underbrace{T(x)_i}_{\text{target}}$$

    **Could the networks cheat?** Yes. If every image got the same vector,
    prediction would be trivial. This is called *collapse*. In I-JEPA,
    gradients update the context encoder and predictor. The target encoder
    changes more slowly, tracking a moving average of the context encoder’s
    weights. This helps keep training stable.

    **V-JEPA** extends the idea to video. It hides blocks across space and
    time. The rolling ball is one simple case. A video model can also use
    frames on both sides of a gap to infer what happened in between.

    The key question is what the representation keeps. A learned vector
    may retain texture, shape, motion or a mix of all three.

    **Read more:** [I-JEPA paper](https://arxiv.org/abs/2301.08243) ·
    [V-JEPA paper](https://arxiv.org/abs/2404.08471)
    """)


if __name__ == "__main__":
    app.run()
