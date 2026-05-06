/** Узкий симулятор шагов trace (assign + print); не для общего выполнения. */

export function pyValueRepr(v, type) {
  if (type === "str") return v;
  if (type === "num") return Number.isInteger(v) ? String(v) : String(v);
  if (type === "bool") return v ? "True" : "False";
  if (v === null) return "None";
  return String(v);
}

function parseLiteral(raw) {
  raw = raw.trim();
  if (raw === "") return null;
  if (
    (raw.startsWith('"') && raw.endsWith('"')) ||
    (raw.startsWith("'") && raw.endsWith("'"))
  ) {
    return {
      type: "str",
      value: raw
        .slice(1, -1)
        .replace(/\\n/g, "\n")
        .replace(/\\t/g, "\t")
        .replace(/\\\\/g, "\\"),
    };
  }
  if (/^-?\d+(\.\d+)?$/.test(raw)) return { type: "num", value: parseFloat(raw) };
  if (raw === "True") return { type: "bool", value: true };
  if (raw === "False") return { type: "bool", value: false };
  if (raw === "None") return { type: "none", value: null };
  return null;
}

function evalExpr(expr, mem) {
  expr = expr.trim();
  if (!expr) return { error: "empty expression" };
  const lit = parseLiteral(expr);
  if (lit) return { ...lit };
  if (/^[A-Za-z_]\w*$/.test(expr)) {
    if (!(expr in mem)) return { error: `NameError: name '${expr}' is not defined` };
    return mem[expr];
  }
  const opMatch = expr.match(/^(.*?)\s*(\+|-|\*\*|\*|\/\/|\/|%)\s*(.*)$/);
  if (opMatch) {
    const left = evalExpr(opMatch[1], mem);
    if (left.error) return left;
    const op = opMatch[2];
    const right = evalExpr(opMatch[3], mem);
    if (right.error) return right;
    if (left.type === "str" && right.type === "str" && op === "+") {
      return { type: "str", value: left.value + right.value };
    }
    if (left.type === "str" !== (right.type === "str")) {
      return {
        error: `TypeError: unsupported operand type(s) for ${op}: '${left.type}' and '${right.type}'`,
      };
    }
    if (left.type === "num" && right.type === "num") {
      let v;
      switch (op) {
        case "+":
          v = left.value + right.value;
          break;
        case "-":
          v = left.value - right.value;
          break;
        case "*":
          v = left.value * right.value;
          break;
        case "/":
          v = left.value / right.value;
          break;
        case "//":
          v = Math.floor(left.value / right.value);
          break;
        case "%":
          v = left.value % right.value;
          break;
        case "**":
          v = Math.pow(left.value, right.value);
          break;
        default:
          return { error: `unsupported op ${op}` };
      }
      return { type: "num", value: v };
    }
    return { error: "unsupported operand" };
  }
  return { error: `cannot evaluate: ${expr}` };
}

export function runPython(source, opts = {}) {
  const lines = source.split("\n");
  const mem = {};
  const memOrder = [];
  const output = [];
  const steps = [];
  let error = null;
  let errorLine = -1;
  const stdinQueue = [];
  if (opts.stdinText != null && String(opts.stdinText).trim() !== "") {
    for (const ln of String(opts.stdinText).replace(/\r\n/g, "\n").split("\n")) {
      stdinQueue.push(ln);
    }
  }

  const snapshotMem = () =>
    memOrder.map((n) => ({ name: n, type: mem[n].type, value: mem[n].value }));

  for (let i = 0; i < lines.length; i++) {
    const raw = lines[i];
    const line = raw.replace(/#.*$/, "").trim();
    if (!line) continue;
    const inputAssign = line.match(
      /^([A-Za-z_]\w*)\s*=\s*input\s*\(([^)]*)\)\s*$/,
    );
    if (inputAssign) {
      const name = inputAssign[1];
      const val = stdinQueue.length ? stdinQueue.shift() : "";
      if (!(name in mem)) memOrder.push(name);
      mem[name] = { type: "str", value: val };
      steps.push({
        lineIndex: i,
        kind: "assign",
        memorySnapshot: snapshotMem(),
        newName: name,
        outputAppend: null,
      });
      continue;
    }
    const assign = line.match(/^([A-Za-z_]\w*)\s*=\s*(.+)$/);
    if (assign && !line.startsWith("==")) {
      const name = assign[1];
      const val = evalExpr(assign[2], mem);
      if (val.error) {
        error = val.error;
        errorLine = i;
        break;
      }
      if (!(name in mem)) memOrder.push(name);
      mem[name] = val;
      steps.push({
        lineIndex: i,
        kind: "assign",
        memorySnapshot: snapshotMem(),
        newName: name,
        outputAppend: null,
      });
      continue;
    }
    const printMatch = line.match(/^print\s*\((.*)\)\s*$/);
    if (printMatch) {
      const arg = printMatch[1];
      let outStr;
      if (arg.trim() === "") outStr = "";
      else {
        const v = evalExpr(arg, mem);
        if (v.error) {
          error = v.error;
          errorLine = i;
          break;
        }
        outStr = pyValueRepr(v.value, v.type);
      }
      output.push(outStr);
      steps.push({
        lineIndex: i,
        kind: "print",
        memorySnapshot: snapshotMem(),
        newName: null,
        outputAppend: outStr,
      });
      continue;
    }
    error = `SyntaxError: unsupported line for simulator: ${line}`;
    errorLine = i;
    break;
  }
  return { output, memory: snapshotMem(), error, errorLine, steps };
}
