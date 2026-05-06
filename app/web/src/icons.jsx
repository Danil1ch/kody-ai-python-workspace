import React from "react";

export function Icon({
  name,
  size = 14,
  color = "currentColor",
  strokeWidth = 1.6,
  style,
}) {
  const props = {
    width: size,
    height: size,
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: color,
    strokeWidth,
    strokeLinecap: "round",
    strokeLinejoin: "round",
    style,
  };
  switch (name) {
    case "chevron-right":
      return (
        <svg {...props}>
          <polyline points="9 6 15 12 9 18" />
        </svg>
      );
    case "play":
      return (
        <svg {...props} fill="currentColor" stroke="none">
          <polygon points="6 4 20 12 6 20 6 4" />
        </svg>
      );
    case "step-back":
      return (
        <svg {...props}>
          <polyline points="15 6 9 12 15 18" />
        </svg>
      );
    case "step-forward":
      return (
        <svg {...props}>
          <polyline points="9 6 15 12 9 18" />
        </svg>
      );
    case "rotate":
      return (
        <svg {...props}>
          <polyline points="1 4 1 10 7 10" />
          <path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10" />
        </svg>
      );
    case "check":
      return (
        <svg {...props}>
          <polyline points="20 6 9 17 4 12" />
        </svg>
      );
    case "x":
      return (
        <svg {...props}>
          <line x1="18" y1="6" x2="6" y2="18" />
          <line x1="6" y1="18" x2="18" y2="6" />
        </svg>
      );
    case "lightbulb":
      return (
        <svg {...props}>
          <path d="M9 18h6" />
          <path d="M10 22h4" />
          <path d="M12 2a7 7 0 0 0-4 12.7c.7.7 1 1.6 1 2.5V18h6v-.8c0-.9.3-1.8 1-2.5A7 7 0 0 0 12 2z" />
        </svg>
      );
    case "target":
      return (
        <svg {...props}>
          <circle cx="12" cy="12" r="9" />
          <circle cx="12" cy="12" r="5" />
          <circle cx="12" cy="12" r="1.4" fill="currentColor" stroke="none" />
        </svg>
      );
    case "lock":
      return (
        <svg {...props}>
          <rect x="4" y="11" width="16" height="10" rx="2" />
          <path d="M8 11V8a4 4 0 0 1 8 0v3" />
        </svg>
      );
    case "trophy":
      return (
        <svg {...props}>
          <path d="M8 21h8" />
          <path d="M12 17v4" />
          <path d="M7 4h10v5a5 5 0 0 1-10 0V4z" />
          <path d="M7 6H4v2a3 3 0 0 0 3 3" />
          <path d="M17 6h3v2a3 3 0 0 1-3 3" />
        </svg>
      );
    case "flame":
      return (
        <svg {...props}>
          <path d="M12 22c4.5 0 8-3.6 8-8 0-4-3-6-3-9 0-1.5-1-2-2-2-1 1.5-2 3-2 5 0 1-1 2-2 2s-2-1-2-2c0-1.5.5-3 1-4-3 1-6 4-6 9 0 4.5 3.5 9 8 9z" />
        </svg>
      );
    case "settings":
      return (
        <svg {...props}>
          <circle cx="12" cy="12" r="3" />
          <path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 0 1-4 0v-.1a1.7 1.7 0 0 0-1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 0 1 0-4h.1a1.7 1.7 0 0 0 1.5-1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3h.1a1.7 1.7 0 0 0 1-1.5V3a2 2 0 0 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8v.1a1.7 1.7 0 0 0 1.5 1H21a2 2 0 0 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z" />
        </svg>
      );
    case "memory":
      return (
        <svg {...props}>
          <rect x="3" y="6" width="18" height="12" rx="2" />
          <line x1="8" y1="6" x2="8" y2="18" />
          <line x1="14" y1="6" x2="14" y2="18" />
        </svg>
      );
    case "terminal":
      return (
        <svg {...props}>
          <polyline points="4 7 9 12 4 17" />
          <line x1="11" y1="17" x2="18" y2="17" />
        </svg>
      );
    case "code":
      return (
        <svg {...props}>
          <polyline points="16 18 22 12 16 6" />
          <polyline points="8 6 2 12 8 18" />
        </svg>
      );
    case "edit":
      return (
        <svg {...props}>
          <path d="M11 4H5a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h13a2 2 0 0 0 2-2v-6" />
          <path d="M18.5 2.5a2.1 2.1 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z" />
        </svg>
      );
    case "send":
      return (
        <svg {...props} viewBox="0 0 24 24" fill="currentColor" stroke="none">
          <path d="M2 21l21-9L2 3v7l15 2-15 2v7z" />
        </svg>
      );
    case "sparkles":
      return (
        <svg {...props}>
          <path d="M12 3l1.5 4.5L18 9l-4.5 1.5L12 15l-1.5-4.5L6 9l4.5-1.5L12 3z" />
          <path d="M19 15l.7 2.3L22 18l-2.3.7L19 21l-.7-2.3L16 18l2.3-.7L19 15z" />
        </svg>
      );
    case "py":
      return (
        <svg width={size} height={size} viewBox="0 0 24 24" fill="none">
          <path
            d="M12 3c-3 0-3 1.5-3 3v2h6v1H6c-2 0-3 1.5-3 4s1 4 3 4h2v-2c0-1.5 1-3 3-3h4c1.7 0 3-1 3-3V6c0-1.5-1.5-3-3-3h-3z"
            fill="#3b82c4"
          />
          <circle cx="11" cy="6" r="0.7" fill="#fff" />
          <path
            d="M12 21c3 0 3-1.5 3-3v-2H9v-1h9c2 0 3-1.5 3-4s-1-4-3-4h-2v2c0 1.5-1 3-3 3H9c-1.7 0-3 1-3 3v3c0 1.5 1.5 3 3 3h3z"
            fill="#ffd43b"
          />
          <circle cx="13" cy="18" r="0.7" fill="#fff" />
        </svg>
      );
    default:
      return null;
  }
}
