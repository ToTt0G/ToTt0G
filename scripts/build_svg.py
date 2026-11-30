#!/usr/bin/env python3
"""Write assets/header-light.svg and assets/header-dark.svg.

Minimalist transparent SVG header with 45-degree PCB traces routing animated
signal pulses into a 2U basement server rack blade. Pure XML + CSS, zero
JavaScript, explicit integer viewBox, and prefers-reduced-motion support.

Usage: python3 scripts/build_svg.py
"""
import pathlib
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

W, H = 880, 148
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "dark": {
        "fg": "#f0f6fc",
        "muted": "#8b949e",
        "subtle": "#6e7681",
        "line": "#30363d",
        "accent": "#e5534b",
        "accent2": "#e3b341",
        "trace": "#388bfd",
        "green": "#3fb950",
        "fill_soft": "rgba(240,246,252,0.05)",
    },
    "light": {
        "fg": "#1f2328",
        "muted": "#59636e",
        "subtle": "#6e7781",
        "line": "#d0d7de",
        "accent": "#cf222e",
        "accent2": "#9a6700",
        "trace": "#0969da",
        "green": "#1a7f37",
        "fill_soft": "rgba(31,35,40,0.04)",
    },
}


def render_svg(theme):
    c = THEMES[theme]
    # Clean 45-degree PCB traces originating from vias and terminating into the 2U rack (y = 38..110)
    traces = [
        ("M426 112 L526 112 L558 80 L718 80", "trace-hi"),
        ("M446 122 L534 122 L566 90 L718 90", "trace"),
        ("M466 132 L542 132 L574 100 L718 100", "trace"),
        ("M512 42 L582 42 L608 68 L718 68", "trace-soft"),
        ("M532 32 L590 32 L616 58 L718 58", "trace-soft"),
    ]
    vias = [
        (426, 112), (446, 122), (466, 132),
        (512, 42), (532, 32),
        (558, 80), (608, 68), (668, 80), (668, 100),
    ]
    via_svg = [
        f'<circle class="via-ring" cx="{vx}" cy="{vy}" r="3.4"/>'
        f'<circle class="via-hole" cx="{vx}" cy="{vy}" r="1.4"/>'
        for vx, vy in vias
    ]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
  <title id="t">Luka Koehler — Gothenburg, Sweden — Cyber, SWE, Hardware</title>
  <style>
    text {{ font-family: {SANS}; }}
    .name {{ font-weight: 650; fill: {c['fg']}; letter-spacing: -1px; }}
    .place {{ fill: {c['muted']}; }}
    .mono {{ font-family: {MONO}; font-size: 11px; fill: {c['muted']}; letter-spacing: 0.4px; }}
    .mono-hi {{ fill: {c['fg']}; }}
    .silk {{ font-family: {MONO}; font-size: 9.5px; fill: {c['subtle']}; letter-spacing: 0.5px; }}
    .rule {{ stroke: {c['line']}; stroke-width: 1; }}
    .trace {{ fill: none; stroke: {c['line']}; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; }}
    .trace-soft {{ fill: none; stroke: {c['line']}; stroke-width: 1.1; stroke-linecap: round; stroke-linejoin: round; opacity: 0.7; }}
    .trace-hi {{ fill: none; stroke: {c['muted']}; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; opacity: 0.78; }}
    .pulse {{ fill: none; stroke: {c['accent']}; stroke-width: 2.3; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 26 320; stroke-dashoffset: 26; animation: travel 4.6s cubic-bezier(0.4, 0, 0.2, 1) infinite; }}
    .pulse2 {{ fill: none; stroke: {c['trace']}; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 18 260; stroke-dashoffset: 18; animation: travel2 4.6s cubic-bezier(0.4, 0, 0.2, 1) infinite; }}
    .via-ring {{ fill: none; stroke: {c['muted']}; stroke-width: 1.2; opacity: 0.85; }}
    .via-hole {{ fill: {c['fg']}; opacity: 0.55; }}
    .rack-box {{ fill: {c['fill_soft']}; stroke: {c['fg']}; stroke-width: 1.25; }}
    .rack-div {{ stroke: {c['line']}; stroke-width: 1; }}
    .rack-vent {{ stroke: {c['muted']}; stroke-width: 1.1; opacity: 0.65; }}
    .led-ok {{ fill: {c['green']}; }}
    .led-tx {{ fill: {c['accent']}; animation: ping 4.6s ease-in-out infinite; }}
    .led-amb {{ fill: {c['accent2']}; animation: blink 5.4s ease-in-out infinite; }}
    @keyframes travel {{
      0% {{ stroke-dashoffset: 30; opacity: 0; }}
      8% {{ opacity: 1; }}
      66% {{ stroke-dashoffset: -310; opacity: 1; }}
      74%, 100% {{ stroke-dashoffset: -310; opacity: 0; }}
    }}
    @keyframes travel2 {{
      0%, 22% {{ stroke-dashoffset: 22; opacity: 0; }}
      30% {{ opacity: 0.95; }}
      82% {{ stroke-dashoffset: -235; opacity: 0.95; }}
      90%, 100% {{ stroke-dashoffset: -235; opacity: 0; }}
    }}
    @keyframes ping {{
      0%, 58%, 84%, 100% {{ opacity: 0.22; }}
      68%, 74% {{ opacity: 1; }}
    }}
    @keyframes blink {{
      0%, 78%, 100% {{ opacity: 0.9; }}
      86% {{ opacity: 0.2; }}
    }}
    @media (prefers-reduced-motion: reduce) {{ .pulse, .pulse2, .led-tx, .led-amb {{ animation: none; }} .pulse, .pulse2 {{ opacity: 0; }} }}
    .narrow {{ display: none; }}
    @media (max-width: 560px) {{ .wide {{ display: none; }} .narrow {{ display: inline; }} }}
  </style>

  <line class="rule" x1="0" y1="{H - 0.5}" x2="{W}" y2="{H - 0.5}"/>

  <g class="wide">
    <text class="name" x="0" y="58" font-size="45">Luka Koehler</text>
    <text class="place" x="1" y="88" font-size="16">Gothenburg, Sweden · @ToTt0G</text>
    <text class="mono" x="1" y="122"><tspan class="mono-hi">CYBER</tspan>  ·  SWE  ·  HARDWARE</text>
  </g>

  <g class="narrow">
    <text class="name" x="0" y="64" font-size="58">Luka Koehler</text>
    <text class="place" x="1" y="108" font-size="26">Gothenburg, Sweden · @ToTt0G</text>
  </g>

  <g>
    {"".join(f'<path class="{cls}" d="{d}"/>' for d, cls in traces)}
    <path class="pulse" d="M426 112 L526 112 L558 80 L718 80"/>
    <path class="pulse2" d="M512 42 L582 42 L608 68 L718 68"/>
    {"".join(via_svg)}
  </g>

  <g transform="translate(722, 38)">
    <rect class="rack-box" x="0" y="0" width="154" height="72" rx="4"/>
    <line class="rack-div" x1="0" y1="36" x2="154" y2="36"/>
    <circle class="via-ring" cx="8" cy="18" r="2.2"/>
    <circle class="via-ring" cx="8" cy="54" r="2.2"/>
    <circle class="via-ring" cx="146" cy="18" r="2.2"/>
    <circle class="via-ring" cx="146" cy="54" r="2.2"/>
    <g transform="translate(20, 11)">
      <line class="rack-vent" x1="0" y1="0" x2="0" y2="14"/>
      <line class="rack-vent" x1="5" y1="0" x2="5" y2="14"/>
      <line class="rack-vent" x1="10" y1="0" x2="10" y2="14"/>
      <line class="rack-vent" x1="15" y1="0" x2="15" y2="14"/>
      <line class="rack-vent" x1="20" y1="0" x2="20" y2="14"/>
      <line class="rack-vent" x1="25" y1="0" x2="25" y2="14"/>
      <text class="silk" x="36" y="10.5">EZRYDER.US</text>
      <circle class="led-ok" cx="104" cy="7" r="2.6"/>
      <circle class="led-tx" cx="114" cy="7" r="2.6"/>
    </g>
    <g transform="translate(20, 47)">
      <line class="rack-vent" x1="0" y1="0" x2="0" y2="14"/>
      <line class="rack-vent" x1="5" y1="0" x2="5" y2="14"/>
      <line class="rack-vent" x1="10" y1="0" x2="10" y2="14"/>
      <line class="rack-vent" x1="15" y1="0" x2="15" y2="14"/>
      <line class="rack-vent" x1="20" y1="0" x2="20" y2="14"/>
      <line class="rack-vent" x1="25" y1="0" x2="25" y2="14"/>
      <text class="silk" x="36" y="10.5">BASEMENT_01</text>
      <circle class="led-amb" cx="114" cy="7" r="2.8"/>
    </g>
  </g>
</svg>
"""


def main():
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        xml_text = render_svg(theme)
        ET.fromstring(xml_text)
        out_path = OUT / f"header-{theme}.svg"
        out_path.write_text(xml_text, encoding="utf-8")
        print(f"{out_path.relative_to(ROOT)}  {out_path.stat().st_size:,} bytes  (XML OK)")


if __name__ == "__main__":
    main()
