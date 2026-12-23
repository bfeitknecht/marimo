# /// script
# [tool.marimo.display]
# theme = "system"
# ///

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

    Start with one phrase. Follow the model’s first choice on one path
    and its last choice on the other. Each path continues from its own text.
    """)


@app.cell
def _(mo):
    mo.iframe(
        r"""
    <!doctype html>
    <html lang="en">
    <meta charset="utf-8">
    <style>
      :root {
        color-scheme: light;
        --paper:#fff; --ink:#162034; --muted:#475569; --rule:#dce1ea;
        --green:#006554; --mint:#e4f8f0; --red:#aa3520; --peach:#fff0e6;
      }
      @media (prefers-color-scheme: dark) {
        :root {
          color-scheme: dark;
          --paper:#17191d; --ink:#f5f6fb; --muted:#c2c9d5; --rule:#404651;
          --green:#74eed1; --mint:#10352e; --red:#ffae8d; --peach:#402723;
        }
      }
      * { box-sizing:border-box }
      body { margin:0; background:var(--paper); color:var(--ink); font:16px/1.5 system-ui,sans-serif; -webkit-text-size-adjust:100% }
      form { display:grid; grid-template-columns:1fr auto auto; gap:10px; margin:8px 0 }
      input,button,select { min-width:0; font:inherit; color:var(--ink); background:var(--paper); border:1px solid #929bad; border-radius:10px; padding:10px 12px }
      :focus-visible { outline:3px solid #7763f8; outline-offset:-3px }
      button { background:#5037ce; color:white; font-weight:650; border:0; padding-inline:20px; cursor:pointer }
      button:hover { background:#4027ae }
      button:disabled { background:#554d82; cursor:wait }
      input:disabled,select:disabled { opacity:1; -webkit-text-fill-color:var(--ink) }
      small,output { font-size:14px; display:block; color:var(--muted); margin:8px 0 16px }
      section { background:var(--bg); padding:16px 18px; margin:10px 0; border-radius:14px }
      .max { --accent:var(--green); --bg:var(--mint) }
      .min { --accent:var(--red); --bg:var(--peach) }
      header { display:flex; align-items:center; gap:8px; color:var(--accent); font-size:14px; font-weight:700 }
      header span { background:var(--accent); color:var(--bg); border-radius:50%; width:21px; line-height:21px; text-align:center }
      b { color:var(--accent) }
      p { font:1.3rem/1.45 Georgia,serif; white-space:pre-wrap; margin:7px 0 0; overflow-wrap:anywhere }
      p b { word-break:break-all }
      label { font-size:15px; font-weight:650 }
      h3 { margin:26px 0 0; font-size:20px; letter-spacing:-.03em }
      table { border-collapse:collapse; width:100%; font:14px/1.5 ui-monospace,monospace; font-variant-numeric:tabular-nums }
      th,td { border-bottom:1px solid var(--rule); text-align:right; padding:9px 5px }
      th { font:600 13px system-ui; color:var(--muted) }
      :is(th,td):nth-child(2) { color:var(--green) }
      :is(th,td):nth-child(3) { color:var(--red); font-weight:650 }
      :is(th,td):nth-child(-n+3) { text-align:left; overflow-wrap:anywhere }
      td:first-child { color:var(--muted) }
      @media(max-width:510px) {
        form { grid-template-columns:2fr 3fr }
        input { grid-column:1/-1 }
        :is(th,td):first-child { display:none }
        th,td { padding:9px 3px; font-size:13px }
        section { padding:14px }
        p { font-size:1.2rem }
      }
    </style>
    <label for="prompt">Start a sentence</label>
    <form>
      <input id="prompt" maxlength="160" value="One, two, three," required>
      <select aria-label="Length"><option>1 token</option><option selected>6 tokens</option><option>12 tokens</option></select>
      <button>Compare</button>
    </form>
    <output aria-live="polite">DistilGPT‑2 · about 85 MB of weights on first use. Your prompt stays in this browser.</output>
    <div hidden>
      <section class="max"><header><span aria-hidden="true">↑</span>Most likely</header><p></p></section>
      <section class="min"><header><span aria-hidden="true">↓</span>Least likely</header><p></p></section>
      <h3>How unlikely was that?</h3>
      <small id="odds"></small>
      <small>Follow the least likely path, one token per row. Probability and bits refer to the last choice.</small>
      <table>
        <thead><tr><th>Step</th><th>First</th><th>Last</th><th>Probability</th><th>Bits</th></tr></thead>
        <tbody></tbody>
      </table>
      <small>␣ marks a space. A token can be part of a character. Fragments that can’t stand alone appear as IDs, like [#31204].</small>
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
            if (i === 0) {
              const odds = new Intl.NumberFormat("en", {
                notation:"compact", compactDisplay:"long", maximumSignificantDigits:2
              }).format(2**low.bits);
              $("#odds").textContent = `The model gave “${token(low.bottom)}” about a 1 in ${odds} chance of coming next. Its first choice was “${token(low.top)}”.`;
            }
            const row = $("tbody").insertRow();
            for (const text of [i+1,token(low.top),token(low.bottom),(2**-low.bits).toExponential(1),low.bits.toFixed(1)])
              row.insertCell().textContent = text;
            $("div").hidden = false;
            await new Promise(requestAnimationFrame);
          }
          show("DistilGPT‑2 · 50,257 choices per step");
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
