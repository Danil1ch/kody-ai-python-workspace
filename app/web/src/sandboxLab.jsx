import React from "react";
import { Icon } from "./icons.jsx";
import { T } from "./i18n.js";
import { runPython } from "./pyrun.js";
import { runThroughBridge } from "./bridge.js";
import { renderTokens } from "./syntax.jsx";

function highlightLines(source) {
  return source.split("\n").map((line, i) => (
    <div className="editor-line" key={i}>
      {line.length === 0 ? "\u200b" : renderTokens(line, `sb-${i}`)}
    </div>
  ));
}

export function SandboxLab({
  source,
  onSourceChange,
  programStdin = "",
  setProgramStdin,
  runStatus,
  onRunResult,
  showOutput = true,
}) {
  const codeRef = React.useRef(null);
  const lineCount = source.split("\n").length;

  const onScroll = (e) => {
    if (codeRef.current) {
      codeRef.current.scrollTop = e.target.scrollTop;
      codeRef.current.scrollLeft = e.target.scrollLeft;
    }
  };

  const handleRun = async () => {
    try {
      const result = await runThroughBridge(source, runPython, programStdin);
      onRunResult?.({
        outputLines: Array.isArray(result.output) ? result.output : [],
        error: result.error || null,
        ts: Date.now(),
      });
    } catch (e) {
      onRunResult?.({
        outputLines: [],
        error: String(e?.message || T("lab_status_bridge")),
        ts: Date.now(),
      });
    }
  };

  React.useEffect(() => {
    const onKey = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
        e.preventDefault();
        handleRun();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [source, programStdin]);

  const stdoutText =
    runStatus && !runStatus.error ? (runStatus.outputLines || []).join("\n") : "";
  const stderrText = runStatus && runStatus.error ? String(runStatus.error) : "";

  return (
    <div className="sandbox-lab">
      <div className="sandbox-editor card">
        <div className="lab-header">
          <div className="lab-tabs">
            <div className="lab-tab" aria-selected="true">
              <Icon name="py" size={13} />
              <span className="tab-name">main.py</span>
              <span className="dot"></span>
            </div>
          </div>
          <div className="lab-header-right">
            <span className="badge-py">
              <span className="dot"></span>
              {T("lab_python")}
            </span>
          </div>
        </div>

        <div className="lab-body">
          <div className="editor" data-no-gutter={false}>
            <div className="editor-gutter" ref={codeRef}>
              {Array.from({ length: lineCount }, (_, i) => (
                <div key={i}>{i + 1}</div>
              ))}
            </div>
            <div className="editor-wrap">
              <div className="editor-code" aria-hidden="true">
                {highlightLines(source)}
              </div>
              <textarea
                className="editor-text"
                value={source}
                onChange={(e) => onSourceChange?.(e.target.value)}
                onScroll={onScroll}
                spellCheck={false}
                autoCapitalize="off"
                autoCorrect="off"
              />
            </div>
          </div>

          <div className="lab-actionbar">
            <button
              type="button"
              className="btn btn-primary btn-sm"
              onClick={handleRun}
              title={T("lab_btn_run")}
            >
              <Icon name="play" size={10} /> {T("lab_btn_run")}
              <span className="kbd">{T("lab_run_kbd")}</span>
            </button>
            <span className="lab-run-status">
              {!runStatus ? T("lab_status_ready") : runStatus.error ? T("lab_status_err") : T("lab_status_ran")}
            </span>
          </div>

          {typeof setProgramStdin === "function" ? (
            <div className="lab-stdin-block">
              <label className="lab-stdin-label" htmlFor="lab-stdin-ta">
                {T("lab_stdin_label")}
              </label>
              <textarea
                id="lab-stdin-ta"
                className="input lab-stdin-ta"
                rows={2}
                value={programStdin}
                onChange={(e) => setProgramStdin(e.target.value)}
                spellCheck={false}
                placeholder={T("lab_stdin_placeholder")}
              />
            </div>
          ) : null}
        </div>
      </div>

      {showOutput ? (
        <div className="sandbox-output card">
          <div className="lab-panel lab-output-panel">
            <div className="lab-panel-head">
              <Icon name="terminal" size={11} />
              <span>{T("lab_card_output")}</span>
              <span className="lab-panel-meta">
                {runStatus ? new Date(runStatus.ts).toLocaleTimeString() : "—"}
              </span>
            </div>
            {!runStatus ? (
              <div className="lab-panel-body muted">{T("lab_output_empty")}</div>
            ) : runStatus.error ? (
              <div className="lab-panel-body error">
                <div className="lab-err-text">
                  {/^parse bridge\b/i.test(String(stderrText))
                    ? T("lab_status_bridge")
                    : stderrText}
                </div>
              </div>
            ) : (
              <div className="lab-panel-body mono">{stdoutText || T("lab_no_output")}</div>
            )}
          </div>
        </div>
      ) : null}
    </div>
  );
}

