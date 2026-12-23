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

    Type a phrase to see two continuations. One follows the model’s first
    choice at every step. The other follows its last choice.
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
      #prompt { width:100%; margin:8px 0; font:inherit; color:var(--ink); background:var(--paper); border:1px solid #929bad; border-radius:10px; padding:10px 12px }
      :focus-visible { outline:3px solid #7763f8; outline-offset:-3px }
      .length { display:flex; gap:14px; align-items:center }
      #steps { flex:1; min-width:0; margin:0; height:44px; accent-color:#7656ea; cursor:pointer }
      #count { font-variant-numeric:tabular-nums; color:white; background:#5037ce; border-radius:8px; min-width:2.5rem; text-align:center; padding:3px }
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
        :is(th,td):first-child { display:none }
        th,td { padding:9px 3px; font-size:13px }
        section { padding:14px }
        p { font-size:1.2rem }
      }
    </style>
    <label for="prompt">Start a sentence</label>
    <input id="prompt" maxlength="160" value="One, two, three," autocomplete="off">
    <label class="length" for="steps">Tokens
      <input id="steps" type="range" min="1" max="24" value="6">
      <span id="count" aria-hidden="true">6</span>
    </label>
    <output aria-live="polite">Loading DistilGPT‑2 · about 85 MB on first use. Your prompt stays in this browser.</output>
    <div id="results" hidden>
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
    <script id="predictor" type="text/plain">
      const show = message => postMessage({message});
      let tokenizer, model, Tensor;
      async function load() {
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
      load().then(() => postMessage({ready:true})).catch(error => {
        console.error(error);
        show("Could not load DistilGPT‑2. Check your connection and reload the page.");
      });
      async function extremes(ids, past) {
        const tensor = values => new Tensor("int64", BigInt64Array.from(values, BigInt), [1,values.length]);
        const result = await model({
          input_ids:tensor(past ? ids.slice(-1) : ids),
          attention_mask:tensor(Array(ids.length).fill(1)),
          past_key_values:past
        });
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
        const next = model.getPastKeyValues(result);
        result.logits.dispose();
        if (!Number.isFinite(bits)) throw Error("Invalid scores");
        return {top,bottom,bits,next};
      }
      function fragment(id) {
        const text = tokenizer.decode([id]);
        return text.includes("�") ? `[#${id}]` : text;
      }
      const token = id => fragment(id).replaceAll(" ","␣").replaceAll("\n","↵");
      function decode(ids) {
        const text = tokenizer.decode(ids);
        return text.includes("�") ? ids.map(fragment).join("") : text;
      }
      let prefix, likely, unlikely, highPast, lowPast;
      onmessage = async ({data:{prompt,index}}) => {
        try {
          if (index === 0) {
            prefix = tokenizer.encode(prompt);
            if (prefix.length > 64)
              return postMessage({prompt,error:"Try a shorter prompt (up to 64 tokens)."});
            likely = [];
            unlikely = [];
            highPast = lowPast = null;
          }
          const low = await extremes(prefix.concat(unlikely),lowPast);
          const high = index === 0 ? low : await extremes(prefix.concat(likely),highPast);
          // The two paths share the prompt, then keep separate attention caches.
          lowPast = low.next;
          highPast = high.next;
          likely.push(high.top);
          unlikely.push(low.bottom);
          postMessage({prompt,index,most:decode(likely),least:decode(unlikely),
            first:token(low.top),last:token(low.bottom),bits:low.bits});
        } catch (error) {
          console.error(error);
          postMessage({prompt,error:"Could not run the model. Check your connection and edit the prompt to retry."});
        }
      };
    </script>
    <script type="module">
      const $ = s => document.querySelector(s);
      const input = $("#prompt"), steps = $("#steps"), status = $("output");
      const url = URL.createObjectURL(new Blob([$("#predictor").textContent], {type:"text/javascript"}));
      const worker = new Worker(url);
      URL.revokeObjectURL(url);
      const cache = [];
      let ready = false, busy = false, timer;
      function update() {
        const count = steps.valueAsNumber;
        $("#count").textContent = count;
        if (!ready) return;
        const visible = Math.min(count,cache.length);
        $("#results").hidden = !visible;
        if (visible) {
          const result = cache[visible-1];
          for (const [selector,text] of [[".max",result.most],[".min",result.least]]) {
            const bold = document.createElement("b");
            bold.textContent = text;
            $(selector+" p").replaceChildren(input.value,bold);
          }
          for (const row of $("tbody").rows) row.hidden = row.sectionRowIndex >= visible;
        }
        if (!input.value.trim()) {
          status.textContent = "Type a starting phrase.";
        } else if (visible === count) {
          status.textContent = "DistilGPT‑2 · 50,257 choices per step · Runs in your browser";
        } else if (!busy && !timer) {
          busy = true;
          status.textContent = `Predicting token ${visible+1} of ${count}…`;
          worker.postMessage({prompt:input.value,index:visible});
        }
      }
      worker.onmessage = ({data}) => {
        if (data.ready) {
          ready = true;
          return update();
        }
        if (data.message) {
          status.textContent = data.message;
          return;
        }
        busy = false;
        if (data.prompt !== input.value) return update();
        if (data.error) {
          status.textContent = data.error;
          return;
        }
        if (data.index !== cache.length) return update();
        cache.push(data);
        if (data.index === 0) {
          const odds = new Intl.NumberFormat("en", {
            notation:"compact", compactDisplay:"long", maximumSignificantDigits:2
          }).format(2**data.bits);
          $("#odds").textContent = `The model gave “${data.last}” about a 1 in ${odds} chance of coming next. Its first choice was “${data.first}”.`;
        }
        const row = $("tbody").insertRow();
        for (const text of [data.index+1,data.first,data.last,(2**-data.bits).toExponential(1),data.bits.toFixed(1)])
          row.insertCell().textContent = text;
        update();
      };
      worker.onerror = () => { status.textContent = "Could not start the predictor. Reload the page to retry."; };
      input.oninput = () => {
        if (!ready) return;
        clearTimeout(timer);
        cache.length = 0;
        $("tbody").replaceChildren();
        $("#results").hidden = true;
        status.textContent = input.value.trim() ? "Updating…" : "Type a starting phrase.";
        timer = setTimeout(() => { timer = null; update(); }, 200);
      };
      steps.oninput = update;
      update();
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
