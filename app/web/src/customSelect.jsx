import React from "react";
import { createPortal } from "react-dom";
import { T } from "./i18n.js";

/**
 * Тёмный кастомный dropdown (без нативного select) для QWebEngine / dark UI.
 */
export function CustomSelect({
  value,
  options,
  onChange,
  disabled = false,
  placeholder = T("select_placeholder"),
  ariaLabel,
  className = "",
}) {
  const rootRef = React.useRef(null);
  const triggerRef = React.useRef(null);
  const [open, setOpen] = React.useState(false);
  const [menuStyle, setMenuStyle] = React.useState(null);

  const selected = React.useMemo(
    () => options.find((o) => o.value === value),
    [options, value],
  );

  const layoutMenu = React.useCallback(() => {
    const el = triggerRef.current;
    if (!el) return;
    const r = el.getBoundingClientRect();
    const margin = 4;
    const maxH = Math.min(320, window.innerHeight - r.bottom - margin - 16);
    setMenuStyle({
      position: "fixed",
      left: r.left,
      top: r.bottom + margin,
      width: r.width,
      maxHeight: maxH,
      zIndex: 12000,
    });
  }, []);

  React.useLayoutEffect(() => {
    if (!open) return undefined;
    layoutMenu();
    const onWin = () => layoutMenu();
    window.addEventListener("resize", onWin);
    window.addEventListener("scroll", onWin, true);
    return () => {
      window.removeEventListener("resize", onWin);
      window.removeEventListener("scroll", onWin, true);
    };
  }, [open, layoutMenu]);

  React.useEffect(() => {
    if (!open) return undefined;
    const onDocMouse = (e) => {
      const t = e.target;
      if (rootRef.current?.contains(t)) return;
      if (t.closest?.(".kody-select-menu-portal")) return;
      setOpen(false);
    };
    const onDocKey = (e) => {
      if (e.key === "Escape") {
        e.preventDefault();
        e.stopPropagation();
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", onDocMouse, true);
    document.addEventListener("keydown", onDocKey, true);
    return () => {
      document.removeEventListener("mousedown", onDocMouse, true);
      document.removeEventListener("keydown", onDocKey, true);
    };
  }, [open]);

  const label = selected?.label ?? placeholder;

  const menu = open && menuStyle && !disabled && (
    <ul
      className="kody-select-menu kody-select-menu-portal"
      role="listbox"
      style={menuStyle}
      aria-label={ariaLabel}
    >
      {options.map((opt) => {
        const active = opt.value === value;
        return (
          <li
            key={String(opt.value)}
            role="option"
            aria-selected={active}
            className={`kody-select-option${active ? " kody-select-option--selected" : ""}`}
            onMouseDown={(e) => {
              e.preventDefault();
              onChange(opt.value);
              setOpen(false);
            }}
          >
            {opt.label}
          </li>
        );
      })}
    </ul>
  );

  return (
    <div
      className={`kody-select-root ${className}`.trim()}
      ref={rootRef}
    >
      <button
        type="button"
        ref={triggerRef}
        className={`kody-select-trigger${open ? " kody-select-trigger--open" : ""}${disabled ? " kody-select-trigger--disabled" : ""}`}
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-label={ariaLabel}
        disabled={disabled}
        onClick={() => {
          if (disabled) return;
          if (open) setOpen(false);
          else {
            layoutMenu();
            setOpen(true);
          }
        }}
      >
        <span className="kody-select-trigger-text">{label}</span>
        <span className="kody-select-chevron" aria-hidden>
          ▾
        </span>
      </button>
      {typeof document !== "undefined" && menu
        ? createPortal(menu, document.body)
        : null}
    </div>
  );
}
