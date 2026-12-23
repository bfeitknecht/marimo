import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Surprisal")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _(mo):
    mo.md(r"""
    # Surprisal

    **What would a language model be least likely to say?**
    Give the same model two rules. One picks its favourite next token.
    The other always picks its last choice. Each side then continues from
    its own text.
    """)


@app.cell
def _(mo):
    mo.iframe(
        r"""
    <!doctype html>
    <html lang="en">
    <meta charset="utf-8">
    <style>
      * { box-sizing: border-box }
      body { margin: 0; color: #252827; font: 16px/1.45 system-ui,sans-serif }
      form { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 5px }
      input,button,select { font: inherit; color: inherit; background: transparent; border: 1px solid #8887; border-radius: 8px; padding: .55rem }
      input { flex: 1 1 225px; min-width: 0 }
      button { background: #273536; color: white; padding-inline: 1rem; cursor: pointer }
      button:disabled { opacity: .6; cursor: wait }
      small,output { font-size: 13px; display: block; margin: .55rem 0 1rem; opacity: .83 }
      section { border-left: 3px solid var(--accent); background: var(--bg); padding: .85rem 1rem; margin: 12px 0; border-radius: 0 10px 10px 0 }
      .max { --accent: #007368; --bg: #00a5910e }
      .min { --accent: #ad4129; --bg: #f477420e }
      b { color: var(--accent) }
      p { font: 1.2rem/1.45 Georgia,serif; overflow-wrap: anywhere; white-space: pre-wrap; margin: .45rem 0 0 }
      label,h3 { font-size: 14px; font-weight: 600 }
      h3 { margin: 1.3rem 0 .25rem }
      table { border-collapse: collapse; width: 100%; font: 13px/1.5 ui-monospace,monospace; font-variant-numeric: tabular-nums }
      th,td { border-bottom: 1px solid #8884; text-align: right; padding: .35rem .15rem; overflow-wrap: anywhere }
      th { font: 600 12px system-ui }
      td:nth-child(2),td:nth-child(3) { max-width: 10em; white-space: pre-wrap }
      th:first-child,td:first-child { text-align:left }
      @media(prefers-color-scheme:dark) {
        body { color: #e3e4e6; color-scheme: dark }
        .max { --accent:#63dcc7; --bg:#30c0aa16 }
        .min { --accent:#ff9671; --bg:#fa886616 }
        button { background: #ebefed; color: #1d2323 }
      }
    </style>
    <label for="prompt">Start a sentence</label>
    <form>
      <input id="prompt" maxlength="160" value="One, two, three," required>
      <select aria-label="Length"><option>1 token</option><option selected>6 tokens</option><option>12 tokens</option></select>
      <button>Compare</button>
    </form>
    <output aria-live="polite">DistilGPT‑2 · about 85 MB of weights on first use. Your prompt stays in this browser.</output>
    <section class="max">Most likely <p>—</p></section>
    <section class="min">Least likely <p>—</p></section>
    <div hidden>
      <h3>Inside the least likely path</h3>
      <small>At each step, compare the top and bottom choices for the same prefix. Bits measure the surprise of the bottom choice.</small>
      <table>
        <thead><tr><th>Step</th><th>Top</th><th>Bottom</th><th>Probability</th><th>Bits</th></tr></thead>
        <tbody></tbody>
      </table>
      <small>␣ marks a space. A token can be just part of a character. We show unreadable fragments by their token ID, like [#31204].</small>
    </div>
    <script type="module">
      const $ = s => document.querySelector(s);
      const status = $("output");
      const show = message => { status.textContent = message; };
      let tokenizer, model, Tensor;
      async function load() {
        if (model) return;
        show("Loading the model in your browser…");
        const lib = await import("https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1/dist/transformers.min.js");
        lib.env.allowLocalModels = false;
        lib.env.backends.onnx.wasm.numThreads = 1;
        Tensor = lib.Tensor;
        const repo = "Xenova/distilgpt2";
        const revision = "a41c10485c18a64b6606729b6a082330cbd8f49e";
        tokenizer = await lib.AutoTokenizer.from_pretrained(repo, {revision});
        model = await lib.AutoModelForCausalLM.from_pretrained(repo, {
          revision, dtype: "q8", device: "wasm",
          progress_callback: p => {
            if (p.status === "progress" && p.file.endsWith(".onnx") && p.total)
              show(`Loading DistilGPT‑2 · ${Math.round(100*p.loaded/p.total)}%`);
            if (p.status === "done" && p.file.endsWith(".onnx")) show("Starting the model…");
          }
        });
      }
      async function extremes(ids) {
        const n = ids.length;
        const tensor = values => new Tensor("int64", BigInt64Array.from(values, BigInt), [1,n]);
        const result = await model({input_ids:tensor(ids),attention_mask:tensor(Array(n).fill(1))});
        const {data,dims} = result.logits;
        const scores = data.subarray(data.length - dims.at(-1));
        let top = 0, bottom = 0;
        for (let i = 1; i < scores.length; i++) {
          if (scores[i] > scores[top]) top = i;
          if (scores[i] < scores[bottom]) bottom = i;
        }
        let sum = 0;
        for (const score of scores) sum += Math.exp(score - scores[top]);
        const bits = (scores[top] - scores[bottom] + Math.log(sum)) / Math.LN2;
        for (const value of Object.values(result)) value.dispose?.();
        if (!Number.isFinite(bits)) throw Error("Invalid scores");
        return {top,bottom,bits};
      }
      function fragment(id) {
        const text = tokenizer.decode([id]);
        return text.includes("�") ? `[#${id}]` : text;
      }
      const token = id => fragment(id).replaceAll(" ","␣").replaceAll("\n","↵");
      function render(selector, prompt, ids) {
        const bold = document.createElement("b");
        const text = ids.length ? tokenizer.decode(ids) : "";
        bold.textContent = text.includes("�") ? ids.map(fragment).join("") : text;
        $(selector+" p").replaceChildren(prompt,bold);
      }
      $("form").onsubmit = async e => {
        e.preventDefault();
        const prompt = $("#prompt").value;
        const steps = parseInt($("select").value);
        if (!prompt.trim()) return show("Type a starting phrase.");
        for (const el of e.target.elements) el.disabled = true;
        $("tbody").replaceChildren();
        $("div").hidden = true;
        render(".max",prompt,[]);
        render(".min",prompt,[]);
        try {
          await load();
          const prefix = tokenizer.encode(prompt);
          if (prefix.length > 64) return show("Try a shorter prompt (up to 64 tokens).");
          const likely = [], unlikely = [];
          for (let i=0; i<steps; i++) {
            show(`Comparing token ${i+1} of ${steps}…`);
            const low = await extremes(prefix.concat(unlikely));
            const high = i === 0 ? low : await extremes(prefix.concat(likely));
            likely.push(high.top);
            unlikely.push(low.bottom);
            render(".max",prompt,likely);
            render(".min",prompt,unlikely);
            const row = $("tbody").insertRow();
            for (const text of [i+1,token(low.top),token(low.bottom),(2**-low.bits).toExponential(1),low.bits.toFixed(1)])
              row.insertCell().textContent = text;
            $("div").hidden = false;
            await new Promise(requestAnimationFrame);
          }
          show("Compared all 50,257 tokens at every step · DistilGPT‑2, 8-bit weights");
        } catch (error) {
          console.error(error);
          show("Could not run the model. Check your connection and try a recent browser with WebAssembly.");
        } finally {
          for (const el of e.target.elements) el.disabled = false;
        }
      };
    </script>
    </html>
    """,
        height="530px",
    )


@app.cell
def _(mo):
    mo.md(r"""
    ### Why does it get weird?

    The model ranks tokens, not meanings. The last choice might be a rare
    symbol, a fragment of another language, or the same odd token over and over.
    It need not mean the opposite of the first choice.

    Softmax turns scores into probabilities without changing their order.
    Negate the scores and the order flips. We pick the minimum directly,
    with no randomness. This is a greedy choice **one token at a time**,
    not a search for the least likely whole sentence.

    A token with probability $p$ has **surprisal** $-\log_2 p$ bits.
    Ten bits means about one chance in a thousand. Twenty means about one
    in a million. **Entropy** is the average surprisal over all possible
    next tokens, weighted by their probabilities.
    """)


if __name__ == "__main__":
    app.run()
