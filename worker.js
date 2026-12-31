// Runs main.py inside the browser (used on Vercel, where server.py can't run)
// Python itself (Pyodide 314.0.8) is in pyodide/; extra packages come from its CDN
const PACKAGES = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";

const RUNNER = `
import sys, traceback
sys.stdout.reconfigure(line_buffering=True, write_through=True)
sys.path.insert(0, "")
try:
    with open("main.py", encoding="utf-8") as f:
        code = compile(f.read(), "main.py", "exec")
    exec(code, {"__name__": "__main__", "__file__": "main.py"})
except SystemExit:
    pass
except BaseException as e:
    tb = e.__traceback__.tb_next
    traceback.print_exception(type(e), e, tb)
`;

onmessage = async ({ data: { shared, memory } }) => {
  const size = new Int32Array(shared, 0, 1);
  const bytes = new Uint8Array(shared, 4);
  const decoder = new TextDecoder();
  const print = (text) => postMessage({ print: text });
  const write = (chunk) => {
    print(decoder.decode(chunk, { stream: true }));
    return chunk.length;
  };

  // If the browser can't run the engine, Pyodide only logs it and hangs, so show it
  for (const level of ["log", "warn", "error"]) {
    const original = console[level];
    console[level] = (...args) => {
      original(...args);
      const text = args.join(" ");
      if (/wasm|WebAssembly/i.test(text)) print(`\nCouldn't start Python: ${text}\n`);
    };
  }

  // What Jarvis writes to memory.json is kept by the page in this browser
  let py;
  const save = () => {
    if (!py.FS.analyzePath("memory.json").exists) return;
    const now = py.FS.readFile("memory.json", { encoding: "utf8" });
    if (now !== memory) postMessage({ save: (memory = now) });
  };

  try {
    const { loadPyodide } = await import("./pyodide/pyodide.mjs");
    // The part that writes code, spell check, and Stark. If a file doesn't load, he still works without it
    const codexFiles = ["codex.py", "codex_html.py", "codex_library.txt", "codex_python.txt", "codex_reference.txt", "codex_html.txt", "spelling.py", "spelling.txt", "stark.py"];
    const optional = (name, options) => fetch(name, options).then((r) => (r.ok ? r.text() : "")).catch(() => "");
    const [loaded, res, knowledge, ...codex] = await Promise.all([
      loadPyodide({ packageBaseUrl: PACKAGES }),
      fetch("main.py", { cache: "no-store" }),
      // What he knows. If it doesn't load, he still works without it
      optional("knowledge.txt"),
      ...codexFiles.map((name) => optional(name, { cache: "no-cache" })),
    ]);
    py = loaded;
    if (!res.ok) throw new Error("main.py not found");
    const code = await res.text();

    py.setStdout({ write });
    py.setStderr({ write });
    // input(): ask the page for a line, then sleep until it arrives
    py.setStdin({
      stdin() {
        save();
        Atomics.store(size, 0, 0);
        postMessage({ read: true });
        Atomics.wait(size, 0, 0);
        return new TextDecoder().decode(bytes.slice(0, Atomics.load(size, 0)));
      },
    });

    py.FS.writeFile("main.py", code);
    codexFiles.forEach((name, i) => { if (codex[i]) py.FS.writeFile(name, codex[i]); });
    if (knowledge) py.FS.writeFile("knowledge.txt", knowledge);
    if (memory) py.FS.writeFile("memory.json", memory);
    // Broken syntax is reported by the runner below, so ignore it here
    await py.loadPackagesFromImports(code, { messageCallback() {} }).catch(() => {});
    py.runPython(RUNNER);
    save();
  } catch (e) {
    print(`\nCouldn't start Python: ${e}\n`);
  }
  postMessage({ done: true });
};
