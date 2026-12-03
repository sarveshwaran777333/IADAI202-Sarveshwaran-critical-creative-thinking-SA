"""Digital GreenWall - gamified eco-companion prototype (native Streamlit + Plotly 3D).

Run:  streamlit run app.py
3D content (tree avatar, island, AR garden, team towers, eco-terrain) is generated in Python as Plotly
Mesh3d / Surface data. A small injected Three.js layer adds the 3D background and the floating Sprout bot,
which opens an offline chat assistant (same pattern as the MediScope hospital app).
"""
import html
import json
import random
import time
from datetime import date

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Digital GreenWall", page_icon="🌿", layout="wide")

# ----------------------------------------------------------------------------------------------
# Theme (small CSS block only)
# ----------------------------------------------------------------------------------------------
GW_CSS = r"""<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;600;800&family=Fraunces:ital,wght@1,600&display=swap');
@keyframes gwFlow{to{background-position:300% 50%}}
@keyframes gwPulse{0%,100%{box-shadow:0 0 0 0 rgba(183,224,122,.45)}50%{box-shadow:0 0 0 9px rgba(183,224,122,0)}}
@keyframes gwBob{50%{transform:translateY(-7px) rotate(4deg)}}
@keyframes gwFb{50%{background-position:100% 50%}}
html,body,[class*="css"]{font-family:'Bricolage Grotesque',system-ui,sans-serif}
html,body{background:#06130c}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:transparent!important}
#root,.stApp{position:relative;z-index:2}
#gw-bg{position:fixed;inset:0;z-index:0;pointer-events:none}
#gw-bg canvas{display:block;width:100%!important;height:100%!important}
body.gw-nothree #gw-bg{background:linear-gradient(120deg,#06130c,#0f4a2c,#0c3a4a,#06130c);background-size:300% 300%;animation:gwFb 16s ease infinite}
iframe[height="0"]{display:none}
[data-testid="stElementContainer"]:has(>iframe[height="0"]){height:0!important;margin:0!important;overflow:hidden;position:absolute}
[data-testid="stHeader"]{background:rgba(6,19,12,.55)!important;backdrop-filter:blur(14px)}
[data-testid="stSidebar"]{background:linear-gradient(180deg,rgba(11,42,26,.92),rgba(7,22,14,.95))!important;border-right:1px solid rgba(183,224,122,.28)}
h1,h2,h3,h4{color:#f1fbea!important;letter-spacing:-.02em}p,label,li,.stCaption{color:#cfe6d2}
#gw-progress{position:fixed;top:0;left:0;right:0;height:3px;z-index:999999;transform-origin:0 50%;transform:scaleX(0);background:linear-gradient(90deg,#b7e07a,#7fd1e0,#ff8fb1);box-shadow:0 0 14px rgba(183,224,122,.7)}
#gw-cursor{position:fixed;top:0;left:0;width:340px;height:340px;z-index:2;pointer-events:none;border-radius:50%;background:radial-gradient(circle,rgba(183,224,122,.16),rgba(127,209,224,.06) 45%,transparent 70%);mix-blend-mode:screen}
.hero{padding:26px 30px;border-radius:26px;margin-bottom:18px;background:linear-gradient(135deg,rgba(16,64,42,.7),rgba(8,30,22,.7));border:1px solid rgba(183,224,122,.3);backdrop-filter:blur(14px);box-shadow:0 20px 50px rgba(0,0,0,.35)}
.hero-title{font-size:clamp(30px,5vw,56px);font-weight:800;letter-spacing:-.04em;line-height:1;color:#f1fbea}
.hero-title span{background:linear-gradient(100deg,#b7e07a,#7fd1e0,#ff8fb1,#b7e07a);background-size:300%;-webkit-background-clip:text;color:transparent;animation:gwFlow 6s linear infinite}
.hero-sub{margin:10px 0 14px;max-width:62ch;color:#a4c4ad}
.hero-tag{display:inline-block;margin:0 8px 6px 0;padding:4px 12px;border-radius:99px;border:1px solid rgba(183,224,122,.35);font-size:13px;color:#d8ffb0}
.brand{display:flex;align-items:center;gap:12px;margin-bottom:8px}.brand-name{font:italic 600 24px Fraunces,serif;color:#b7e07a}.brand-cap{font-size:12px;color:#8fb59a}
.sprout{width:46px;height:46px;border-radius:50%;display:grid;place-items:center;font-size:26px;background:radial-gradient(circle,#2f8a3a,#0f3a22);animation:gwBob 3s ease-in-out infinite,gwPulse 2.6s infinite}
.section-label{margin:14px 0 4px;font-size:12px;letter-spacing:.08em;color:#8fb59a}
div[data-testid="stMetric"]{background:rgba(10,34,24,.62);border:1px solid rgba(183,224,122,.28);border-radius:18px;padding:14px;backdrop-filter:blur(12px);transition:transform .2s,border-color .3s}
div[data-testid="stMetric"]:hover{transform:translateY(-4px);border-color:#b7e07a}
div[data-testid="stVerticalBlockBorderWrapper"]{border-radius:20px;border-color:rgba(183,224,122,.28)!important;background:rgba(10,34,24,.45);backdrop-filter:blur(10px)}
[data-testid="stPlotlyChart"]{border-radius:20px;overflow:hidden;border:1px solid rgba(183,224,122,.22);background:rgba(6,19,12,.35)}
.stButton>button,.stDownloadButton>button,[data-testid="stFormSubmitButton"]>button{border-radius:99px;border:1px solid rgba(183,224,122,.5);background:linear-gradient(145deg,#1d5a36,#0f3a22);color:#eaffd8;font-weight:600;transition:transform .15s}
.stButton>button:hover{transform:translateY(-2px);border-color:#b7e07a;color:#fff}
.st-key-bot_launch{position:fixed!important;left:-9999px;top:0;width:1px;height:1px;overflow:hidden;opacity:0}
.st-key-bot_launch_sidebar button{width:100%}
#gw-bot{position:fixed;right:18px;bottom:14px;z-index:999998;width:130px;height:160px;cursor:pointer;filter:drop-shadow(0 12px 18px rgba(0,0,0,.45))}
#gw-bot canvas{width:130px;height:160px;display:block}
#gw-bot:focus-visible{outline:2px solid #b7e07a;border-radius:20px}
.gw-bubble{position:absolute;right:92px;top:8px;white-space:nowrap;padding:8px 14px;border-radius:16px 16px 4px 16px;background:#b7e07a;color:#06130c;font-weight:600;font-size:13px;opacity:0;transform:translateX(10px) scale(.9);transition:.35s;pointer-events:none}
#gw-bot.gw-show .gw-bubble{opacity:1;transform:none}
/* ===== 3D TEXT + 3D UI DEPTH ===== */
@keyframes gwLetter{0%,100%{transform:rotateX(0) rotateY(0) translateZ(0)}50%{transform:rotateX(-16deg) rotateY(14deg) translateZ(16px)}}
@keyframes gwFloat3d{50%{transform:perspective(700px) rotateX(5deg) rotateY(-5deg) translateZ(10px)}}
.h3d,.hero-title{perspective:800px;transform-style:preserve-3d}
.h3d .l,.hero-title .l{display:inline-block;transform-style:preserve-3d;transform-origin:50% 100%;animation:gwLetter 5s ease-in-out infinite;animation-delay:calc(var(--i)*.07s);
 color:#e8ffd4;text-shadow:1px 1px 0 #3f9a4a,2px 2px 0 #38893f,3px 3px 0 #317a38,4px 4px 0 #2a6b31,5px 5px 0 #235c2a,7px 8px 14px rgba(0,0,0,.55)}
.hero-title .g .l{color:#b7e07a}
p,label,li,.stCaption,[data-testid="stMarkdownContainer"] h4{text-shadow:0 1px 0 #0d3a1e,0 2px 0 #0a2c17,0 4px 8px rgba(0,0,0,.5)}
[data-testid="stMetricValue"]{text-shadow:1px 1px 0 #3f9a4a,2px 2px 0 #2f7a38,3px 3px 0 #226428,5px 6px 10px rgba(0,0,0,.55);transform:translateZ(20px)}
div[data-testid="stMetric"],div[data-testid="stVerticalBlockBorderWrapper"],.hero{transform-style:preserve-3d;will-change:transform;box-shadow:0 1px 0 rgba(183,224,122,.5),0 10px 0 rgba(8,40,22,.8),0 22px 30px rgba(0,0,0,.4)}
.stButton>button,.stDownloadButton>button,[data-testid="stFormSubmitButton"]>button{box-shadow:0 6px 0 #0a3a1f,0 14px 20px rgba(0,0,0,.4)}
.stButton>button:active,.stDownloadButton>button:active{transform:translateY(5px);box-shadow:0 1px 0 #0a3a1f}
[data-testid="stSidebar"] label{text-shadow:1px 1px 0 #2a6b31,2px 2px 0 #1f5226,3px 4px 6px rgba(0,0,0,.5)}
.sprout{animation:gwBob 3s ease-in-out infinite,gwPulse 2.6s infinite,gwFloat3d 6s ease-in-out infinite}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>"""

st.markdown(GW_CSS, unsafe_allow_html=True)

# ----------------------------------------------------------------------------------------------
# Content / constants
# ----------------------------------------------------------------------------------------------
CHALLENGES = [
    dict(id=1, title="Water a plant", desc="Give one plant a drink and snap it.", level="Easy", pts=10, icon="💧", cat="Plants"),
    dict(id=2, title="Spot a bird", desc="Find any bird. Photo or sketch counts.", level="Easy", pts=10, icon="🐦", cat="Wildlife"),
    dict(id=3, title="No plastic for a day", desc="Skip single-use plastic until bedtime.", level="Medium", pts=25, icon="🚯", cat="Waste"),
    dict(id=4, title="Recycled bottle planter", desc="Turn a bottle into a planter.", level="Medium", pts=30, icon="♻️", cat="Waste"),
    dict(id=5, title="Walk or cycle to class", desc="Leave the ride at home today.", level="Hard", pts=45, icon="🚲", cat="Travel"),
    dict(id=6, title="Compost a week of scraps", desc="Start a bin and log it for 7 days.", level="Hard", pts=60, icon="🪱", cat="Plants"),
]
CATS = ["Plants", "Wildlife", "Waste", "Travel", "Community"]
FACTS = ["A single tree can absorb about 22 kg of CO2 a year.",
         "Five minutes looking at greenery can lower stress.",
         "Composting keeps food waste out of landfill methane.",
         "City birds sing higher to be heard over traffic noise.",
         "A reusable bottle can replace hundreds of plastic ones every year."]
STAGES = ["Seedling", "Sprout", "Sapling", "Young tree", "Full canopy"]
BADGES = [("🌱", "Seedling", 10), ("🐦", "Bird spotter", 20), ("🌿", "Sapling", 50),
          ("♻️", "Recycler", 80), ("🌳", "Canopy", 150), ("🏆", "Legend", 250)]
ACCESSORIES = {"Pink blossom": "#ff8fb1", "Sky bloom": "#7fd1e0", "Sun daisy": "#ffd166", "Lichen bud": "#b7e07a"}
OTHER_TEAMS = {"Moss Ninjas": 140, "Canopy Crew": 128, "Pond Pioneers": 96}
PLOTS = [f"{r}{c}" for r in "ABCD" for c in range(1, 5)]
BG = "rgba(0,0,0,0)"


# ----------------------------------------------------------------------------------------------
# State helpers
# ----------------------------------------------------------------------------------------------
def init_state():
    d = st.session_state
    d.setdefault("points", 0)
    d.setdefault("done", [])
    d.setdefault("proofs", {})
    d.setdefault("accessory", "Pink blossom")
    d.setdefault("plants", [])          # AR garden: dicts with plot, kind, grow
    d.setdefault("last_water", None)
    d.setdefault("feedback", [])
    d.setdefault("claimed", False)
    d.setdefault("game_leaves", 0)
    d.setdefault("game_pts", 0)
    d.setdefault("fact", random.choice(FACTS))


def stage_of(p):
    return 0 if p < 20 else 1 if p < 50 else 2 if p < 100 else 3 if p < 150 else 4


def growth(p):
    return min(1.0, p / 150)


def health(p):
    return min(100, 40 + p / 3)


def show(fig, key):
    """Plotly chart that works across Streamlit versions."""
    try:
        st.plotly_chart(fig, width="stretch", key=key)
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, key=key)


# ----------------------------------------------------------------------------------------------
# Tiny 3D mesh engine: merges every primitive of one colour into one Mesh3d trace
# ----------------------------------------------------------------------------------------------
COL = dict(bark="#7a5230", leaf="#5fc24a", leaf2="#3f9a4a", grass="#4aa84f", soil="#6b4a2e",
           water="#2f9fd0", accent="#ff8fb1", fruit="#ff4d4d", stone="#8a8f8c", cap="#e85a3c",
           stem="#f3ecd8", glow="#d8ff8a")


class Scene:
    def __init__(self):
        self.V = {k: [] for k in COL}
        self.F = {k: [] for k in COL}
        self.n = {k: 0 for k in COL}

    def mesh(self, k, V, F):
        V, F = np.asarray(V, float), np.asarray(F, int)
        self.V[k].append(V)
        self.F[k].append(F + self.n[k])
        self.n[k] += len(V)

    def grid(self, k, X, Y, Z):
        r, c = X.shape
        idx = np.arange(r * c).reshape(r, c)
        a, b, d, e = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel()
        F = np.vstack([np.c_[a, b, d], np.c_[b, e, d]])
        self.mesh(k, np.c_[X.ravel(), Y.ravel(), Z.ravel()], F)

    def tube(self, k, a, b, r0, r1, n=10):
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        d /= np.linalg.norm(d) + 1e-9
        h = np.array([1, 0, 0]) if abs(d[0]) < .9 else np.array([0, 1, 0])
        u = np.cross(d, h)
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        t = np.linspace(0, 2 * np.pi, n + 1)
        ring = lambda c, r: c[:, None] + r * (np.outer(u, np.cos(t)) + np.outer(v, np.sin(t)))
        P = np.stack([ring(a, r0), ring(b, r1)])  # (2,3,n+1)
        self.grid(k, P[:, 0], P[:, 1], P[:, 2])

    def sphere(self, k, c, r, n=10, sq=1.0):
        u, v = np.linspace(0, 2 * np.pi, n + 1), np.linspace(0, np.pi, n)
        X = c[0] + r * np.outer(np.sin(v), np.cos(u))
        Y = c[1] + r * np.outer(np.sin(v), np.sin(u))
        Z = c[2] + r * sq * np.outer(np.cos(v), np.ones_like(u))
        self.grid(k, X, Y, Z)

    def disc(self, k, c, r, n=40):
        t = np.linspace(0, 2 * np.pi, n + 1)
        R = np.linspace(0, r, 3)[:, None]
        self.grid(k, c[0] + R * np.cos(t), c[1] + R * np.sin(t), np.full((3, n + 1), c[2]))

    def box(self, k, x, y, z, dx, dy, dz):
        V = [[x + i * dx, y + j * dy, z + l * dz] for l in (0, 1) for j in (0, 1) for i in (0, 1)]
        F = [[0, 1, 3], [0, 3, 2], [4, 5, 7], [4, 7, 6], [0, 1, 5], [0, 5, 4],
             [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 3, 7], [1, 7, 5]]
        self.mesh(k, V, F)

    def traces(self, colors=None):
        colors = {**COL, **(colors or {})}
        out = []
        for k in COL:
            if self.V[k]:
                V, F = np.vstack(self.V[k]), np.vstack(self.F[k])
            else:
                V, F = np.zeros((3, 3)), np.array([[0, 1, 2]])
            out.append(go.Mesh3d(x=V[:, 0], y=V[:, 1], z=V[:, 2], i=F[:, 0], j=F[:, 1], k=F[:, 2],
                                 color=colors[k], flatshading=True, hoverinfo="skip", name=k,
                                 lighting=dict(ambient=.55, diffuse=.9, specular=.25, roughness=.6),
                                 lightposition=dict(x=200, y=300, z=500)))
        return out


def layout3d(fig, eye=(1.6, 1.6, .8), height=560, zr=(-5, 9), xr=(-7, 7)):
    ax = dict(visible=False, range=list(xr))
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor=BG, showlegend=False,
                      scene=dict(xaxis=ax, yaxis=dict(visible=False, range=list(xr)), zaxis=dict(visible=False, range=list(zr)),
                                 aspectmode="manual", aspectratio=dict(x=1, y=1, z=(zr[1] - zr[0]) / (xr[1] - xr[0])),
                                 camera=dict(eye=dict(x=eye[0], y=eye[1], z=eye[2])), bgcolor=BG))
    return fig


# ----------------------------------------------------------------------------------------------
# World builders
# ----------------------------------------------------------------------------------------------
def build_island(S, g):
    """Floating island: grass top, soil rim, hanging rock, pond, stones, mushrooms, flowers."""
    rng = np.random.default_rng(11)
    S.disc("grass", (0, 0, 0), 5)
    S.tube("soil", (0, 0, 0), (0, 0, -.8), 5, 4.6, 40)
    S.tube("soil", (0, 0, -.8), (0, 0, -4.4), 4.6, .2, 24)
    for _ in range(6):
        a, r = rng.uniform(0, 6.28), rng.uniform(1, 3.2)
        S.tube("soil", (r * np.cos(a), r * np.sin(a), -2), (r * np.cos(a), r * np.sin(a), -rng.uniform(3.4, 5)), .3, .05, 6)
    if g > .4:
        S.disc("water", (-2.4, 1.6, .03), 1.2, 30)
    for _ in range(7):
        a, r = rng.uniform(0, 6.28), rng.uniform(3, 4.4)
        S.sphere("stone", (r * np.cos(a), r * np.sin(a), .1), rng.uniform(.2, .45), 6, .7)
    for i in range(int(6 * max(0, g - .25) / .75 + .99) if g > .25 else 0):
        a, r = i * 1.1 + .5, 2.8 + (i % 3) * .4
        x, y = r * np.cos(a), r * np.sin(a)
        S.tube("stem", (x, y, 0), (x, y, .4), .07, .05, 6)
        S.sphere("cap", (x, y, .42), .3, 8, .55)
    n_f = int(46 * g)
    for i in range(46):
        a, r = rng.uniform(0, 6.28), rng.uniform(1.2, 4.4)
        if i < n_f and (abs(r * np.cos(a) - .6) > 1 or abs(r * np.sin(a) + .4) > 1):
            x, y = r * np.cos(a), r * np.sin(a)
            S.tube("leaf2", (x, y, 0), (x, y, .5), .02, .015, 4)
            S.sphere("accent", (x, y, .55), .14, 6)


def build_tree(S, g, base=(.6, -.4)):
    """Tree avatar: trunk, branches, leaf clumps, fruit. g in 0..1 drives every dimension."""
    tx, ty = base
    h = .5 + 3.2 * g
    S.tube("bark", (tx, ty, 0), (tx, ty, h), .15 + .3 * g, .07 + .1 * g, 12)
    for i in range(int(1 + 5 * g)):
        a, z0 = i * 2.4, h * (.4 + .09 * (i % 4))
        S.tube("bark", (tx, ty, z0), (tx + np.cos(a) * (.6 + .9 * g), ty + np.sin(a) * (.6 + .9 * g), z0 + .5 + .5 * g), .05 + .05 * g, .02, 6)
    n = int(2 + 36 * g)
    rng = np.random.default_rng(5)
    for i in range(n):
        a, rr = i * 2.4, .25 + (i % 7) * .18 * (.3 + g)
        z = h * .85 + (i / max(n, 1)) * 1.9 * g + .2
        S.sphere("leaf" if i % 2 else "leaf2", (tx + rr * np.cos(a), ty + rr * np.sin(a), z), (.3 + .4 * rng.random()) * (.5 + .7 * g), 9)
    if g > .8:
        for i in range(8):
            a = i * .79
            S.sphere("fruit", (tx + 1.3 * np.cos(a), ty + 1.3 * np.sin(a), h + .9 + .3 * (i % 3)), .13, 6)


def tree_scene(g):
    S = Scene()
    build_island(S, g)
    build_tree(S, g)
    return S


def growth_figure(points, accent):
    """Animated avatar: frames replay seedling -> current stage."""
    g = growth(points)
    steps = np.linspace(0, g, 9) if g > 0 else [0.0]
    cols = {"accent": accent}
    fig = go.Figure(data=tree_scene(g).traces(cols))
    fig.frames = [go.Frame(data=tree_scene(s).traces(cols), name=str(i)) for i, s in enumerate(steps)]
    fig.update_layout(
        updatemenus=[dict(type="buttons", x=.02, y=.02, showactive=False, bgcolor="#b7e07a", font=dict(color="#06130c"),
                          buttons=[dict(label="▶ Replay growth", method="animate",
                                        args=[None, dict(frame=dict(duration=450, redraw=True), fromcurrent=False, transition=dict(duration=300))])])],
        sliders=[dict(x=.25, len=.7, y=.02, currentvalue=dict(visible=False), font=dict(color="#a4c4ad"),
                      steps=[dict(label="", method="animate", args=[[str(i)], dict(mode="immediate", frame=dict(duration=0, redraw=True))]) for i in range(len(steps))])])
    return fig


def mini_plant(S, kind, x, y, g, accent_unused=None):
    g = max(.05, min(1, g))
    if kind == "Fern":
        for i in range(7):
            a = i * .9
            S.tube("leaf", (x, y, 0), (x + .5 * g * np.cos(a), y + .5 * g * np.sin(a), .6 * g), .03, .01, 5)
    elif kind == "Flower":
        S.tube("leaf2", (x, y, 0), (x, y, .9 * g), .04, .03, 6)
        S.sphere("accent", (x, y, .95 * g), .22 * g + .05, 8)
    else:
        S.tube("bark", (x, y, 0), (x, y, 1.1 * g), .07 * g + .02, .04, 6)
        S.sphere("leaf", (x, y, 1.2 * g + .15), .45 * g + .08, 9)


def garden_figure(plants, selected, last_water, accent):
    S = Scene()
    S.disc("soil", (0, 0, -.02), 4.6, 4)
    S.box("grass", -3.6, -3.6, -.3, 7.2, 7.2, .28)
    S.box("bark", -3.9, -3.9, -.9, 7.8, 7.8, .6)
    for p in plants:
        r, c = "ABCD".index(p["plot"][0]), int(p["plot"][1]) - 1
        mini_plant(S, p["kind"], c * 1.7 - 2.55, r * 1.7 - 2.55, p["grow"])
    fig = go.Figure(S.traces({"accent": accent}))
    r, c = "ABCD".index(selected[0]), int(selected[1]) - 1
    t = np.linspace(0, 2 * np.pi, 40)
    cx, cy = c * 1.7 - 2.55, r * 1.7 - 2.55
    fig.add_trace(go.Scatter3d(x=cx + .75 * np.cos(t), y=cy + .75 * np.sin(t), z=np.full(40, .05), mode="lines",
                               line=dict(color="#b7e07a", width=6), hoverinfo="skip"))
    if last_water:
        r2, c2 = "ABCD".index(last_water[0]), int(last_water[1]) - 1
        rng = np.random.default_rng(3)
        fig.add_trace(go.Scatter3d(x=c2 * 1.7 - 2.55 + rng.normal(0, .25, 60), y=r2 * 1.7 - 2.55 + rng.normal(0, .25, 60),
                                   z=rng.uniform(.3, 3, 60), mode="markers", marker=dict(size=3, color="#9fe3ff", opacity=.8), hoverinfo="skip"))
    return layout3d(fig, eye=(1.3, 1.5, 1.1), height=520, zr=(-1, 5), xr=(-5, 5))


def team_figure(teams, accent):
    S = Scene()
    names, tops = [], []
    for i, (n, p) in enumerate(teams):
        you = n.startswith("Root")
        S.box("accent" if you else "leaf", i * 2.4 - 3.6, -.8, 0, 1.6, 1.6, max(.3, p / 40))
        names.append(f"{n}<br>{p} pts")
        tops.append(max(.3, p / 40) + .5)
    fig = go.Figure(S.traces({"accent": accent}))
    fig.add_trace(go.Scatter3d(x=[i * 2.4 - 2.8 for i in range(len(teams))], y=[0] * len(teams), z=tops, mode="text", text=names,
                               textfont=dict(color="#eaf6e4", size=13), hoverinfo="skip"))
    return layout3d(fig, eye=(1.5, -1.9, .8), height=460, zr=(0, 9), xr=(-6, 6))


def terrain_figure(points):
    """Eco-activity landscape: last 14 days x 5 categories, shaped by the user's real totals."""
    rng = np.random.default_rng(date.today().toordinal() % 1000)
    base = rng.uniform(1, 6, (5, 14))
    done_cats = [c["cat"] for c in CHALLENGES if c["id"] in st.session_state.done]
    for c in done_cats:
        base[CATS.index(c), -3:] += 6
    base[:, -1] += points / 30
    fig = go.Figure(go.Surface(z=base, x=list(range(-13, 1)), y=CATS, colorscale=[[0, "#0b3d2e"], [.5, "#3f9a4a"], [1, "#d8ff8a"]],
                               showscale=False, contours=dict(z=dict(show=True, usecolormap=True, project_z=True))))
    fig.update_layout(height=420, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor=BG,
                      scene=dict(xaxis=dict(title="Days ago", color="#a4c4ad"), yaxis=dict(title="", color="#a4c4ad"),
                                 zaxis=dict(title="Eco-score", color="#a4c4ad"), bgcolor=BG, camera=dict(eye=dict(x=1.7, y=-1.7, z=.9))))
    return fig


def gauge(value, title, color, maxv=100, suffix=""):
    fig = go.Figure(go.Indicator(mode="gauge+number", value=value, number=dict(suffix=suffix, font=dict(color="#eaf6e4")),
                                 title=dict(text=title, font=dict(color="#a4c4ad", size=15)),
                                 gauge=dict(axis=dict(range=[0, maxv], tickcolor="#a4c4ad"), bar=dict(color=color), bgcolor="rgba(255,255,255,.07)", borderwidth=0)))
    fig.update_layout(height=230, margin=dict(l=20, r=20, t=50, b=10), paper_bgcolor=BG)
    return fig


def radar_figure():
    tot = {c: 0 for c in CATS}
    for c in CHALLENGES:
        if c["id"] in st.session_state.done:
            tot[c["cat"]] += c["pts"]
    vals = list(tot.values())
    fig = go.Figure(go.Scatterpolar(r=vals + vals[:1], theta=CATS + CATS[:1], fill="toself", line=dict(color="#b7e07a"), fillcolor="rgba(183,224,122,.3)"))
    fig.update_layout(height=320, margin=dict(l=40, r=40, t=20, b=20), paper_bgcolor=BG, font=dict(color="#eaf6e4"),
                      polar=dict(bgcolor=BG, radialaxis=dict(range=[0, max(60, max(vals) + 10)], gridcolor="rgba(255,255,255,.15)")))
    return fig


# ----------------------------------------------------------------------------------------------
# Actions
# ----------------------------------------------------------------------------------------------
def submit_challenge(ch, file, note):
    if ch["id"] in st.session_state.done:
        return
    before = stage_of(st.session_state.points)
    st.session_state.done.append(ch["id"])
    st.session_state.points += ch["pts"]
    st.session_state.proofs[ch["id"]] = file.getvalue() if file else note
    st.toast(f"Proof received! +{ch['pts']} points 🌿", icon="🌱")
    if stage_of(st.session_state.points) > before:
        st.toast(f"Your avatar grew: {STAGES[stage_of(st.session_state.points)]} 🎉", icon="🌳")
        st.balloons()


def water_plot(plot):
    for p in st.session_state.plants:
        if p["plot"] == plot:
            p["grow"] = min(1.0, p["grow"] + .25)
            st.session_state.last_water = plot
            st.toast(f"Watered {plot} 💧", icon="💧")
            return
    st.toast("Nothing planted there yet. Plant a seed first.", icon="🌱")


# ----------------------------------------------------------------------------------------------
# Page sections
# ----------------------------------------------------------------------------------------------
def sidebar():
    p, s = st.session_state.points, stage_of(st.session_state.points)
    with st.sidebar:
        st.markdown("## 🌿 Digital GreenWall")
        st.caption("Grow a living wall by going outside.")
        st.metric("Eco-points", p)
        st.metric("Eco score", eco_total(), eco_rank())
        st.progress(growth(p), text=f"Avatar stage: {STAGES[s]}")
        nxt = [20, 50, 100, 150, 150][s]
        st.caption("Full canopy reached! 🌳" if p >= 150 else f"{nxt - p} points to the next stage")
        st.divider()
        st.markdown("**Simulated notifications**")
        if st.button("Send me a reminder"):
            st.toast(random.choice(["Your tree is thirsty. Try a 2-minute watering task! 💧",
                                    "A bird was spotted nearby. Can you find one? 🐦",
                                    "Your team needs 1 more task to hit the weekly goal 🌱"]), icon="🔔")
        st.divider()
        st.caption("Accessibility: all 3D scenes can be dragged, and every number is also shown as text.")


def tab_home():
    p = st.session_state.points
    h3d("Grow a living wall outdoors", 1)
    st.caption(f"Did you know? {st.session_state.fact}")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Stage", STAGES[stage_of(p)])
    c2.metric("Eco-points", p)
    c3.metric("Avatar health", f"{health(p):.0f}%")
    c4.metric("Tasks done", f"{len(st.session_state.done)}/{len(CHALLENGES)}")
    c5.metric("Eco score", eco_total(), eco_rank())
    left, right = st.columns([3, 1])
    with right:
        st.markdown("#### Camera")
        ang = st.slider("Orbit angle", 0, 360, 45, help="Or drag the 3D scene directly.")
        elev = st.slider("Height", 0.2, 2.0, .8)
        st.markdown("#### Avatar accessory")
        st.session_state.accessory = st.selectbox("Blossom colour", list(ACCESSORIES), index=list(ACCESSORIES).index(st.session_state.accessory))
        st.caption("Press ▶ in the scene to replay your tree's growth.")
    with left:
        fig = growth_figure(p, ACCESSORIES[st.session_state.accessory])
        a = np.radians(ang)
        layout3d(fig, eye=(2.1 * np.cos(a), 2.1 * np.sin(a), elev))
        show(fig, "home3d")


def tab_challenges():
    h3d("Daily eco-challenges")
    lvl = st.radio("Level", ["All", "Easy", "Medium", "Hard"], horizontal=True)
    items = [c for c in CHALLENGES if lvl == "All" or c["level"] == lvl]
    cols = st.columns(3)
    for i, ch in enumerate(items):
        with cols[i % 3].container(border=True):
            st.markdown(f"### {ch['icon']} {ch['title']}")
            st.caption(f"{ch['desc']}  \n**{ch['level']}** · {ch['pts']} pts · {ch['cat']}")
            if ch["id"] in st.session_state.done:
                st.success("Completed ✓")
                proof = st.session_state.proofs.get(ch["id"])
                if isinstance(proof, bytes):
                    st.image(proof, caption="Your proof")
                elif proof:
                    st.caption(f"Your note: {proof}")
            else:
                f = st.file_uploader("Photo proof", type=["png", "jpg", "jpeg"], key=f"up{ch['id']}")
                n = st.text_input("Or a short note", key=f"note{ch['id']}", placeholder="What did you do?")
                if st.button("Submit proof", key=f"sub{ch['id']}", disabled=not (f or n.strip())):
                    submit_challenge(ch, f, n.strip())
                    st.rerun()


def tab_dashboard():
    p = st.session_state.points
    h3d("Your progress")
    st.markdown("#### Eco score and live stats (3D)")
    show(eco_figure(), "eco_dash")
    show(bars3d_figure([("Health %", round(health(p)), 100, "water"), ("Points", p, 150, "leaf"), ("CO2 kg", round(p * .12, 1), 30, "accent")],
                       ACCESSORIES[st.session_state.accessory], height=380), "stats3d")
    st.markdown("#### Eco-activity landscape (3D)")
    st.caption("Peaks show the days and categories where you were most active. Drag to rotate.")
    show(spin(terrain_figure(p), 2.2, .9), "terrain")
    a, b = st.columns(2)
    with a:
        st.markdown("#### Points by category")
        show(bars3d_figure(cat_items(), ACCESSORIES[st.session_state.accessory], height=400), "cat3d")
    with b:
        st.markdown("#### Impact summary")
        df = pd.DataFrame([dict(Challenge=c["title"], Category=c["cat"], Points=c["pts"]) for c in CHALLENGES if c["id"] in st.session_state.done])
        if df.empty:
            st.info("Complete your first challenge to see your impact here.")
        else:
            st.dataframe(df, hide_index=True)
        st.caption("CO2 figures are a simple guide (0.12 kg per point), not a scientific measurement.")


def tab_ar():
    h3d("AR garden (simulated)")
    st.caption("A storyboard-style AR simulation: plant, water and watch your tiny garden grow beside your desk.")
    c1, c2 = st.columns([1, 3])
    with c1:
        plot = st.selectbox("Garden plot", PLOTS)
        kind = st.radio("Seed", ["Fern", "Flower", "Tree"], horizontal=True)
        if st.button("Plant seed 🌱"):
            if any(p["plot"] == plot for p in st.session_state.plants):
                st.toast("That plot is taken. Pick another.", icon="⚠️")
            else:
                st.session_state.plants.append(dict(plot=plot, kind=kind, grow=.1))
                st.toast(f"Planted a {kind.lower()} in {plot}", icon="🌱")
        if st.button("Water this plot 💧"):
            water_plot(plot)
        if st.button("Clear garden"):
            st.session_state.plants, st.session_state.last_water = [], None
        st.metric("Plants", len(st.session_state.plants))
        mature = sum(p["grow"] >= 1 for p in st.session_state.plants)
        st.caption(f"{mature} fully grown. Each watering adds 25% growth.")
    with c2:
        show(garden_figure(st.session_state.plants, plot, st.session_state.last_water, ACCESSORIES[st.session_state.accessory]), "ar3d")


def tab_teams():
    p = st.session_state.points
    h3d("Team mission: Root Squad")
    teams = sorted([*OTHER_TEAMS.items(), ("Root Squad (you)", p + 100)], key=lambda t: -t[1])
    goal, total = 400, p + 100 + 60
    st.progress(min(1, total / goal), text=f"Weekly mission: {total}/{goal} team points")
    st.caption("Mission complete! 🎉" if total >= goal else "Every task counts. Your team grows together.")
    a, b = st.columns([3, 2])
    with a:
        show(team_figure(teams, ACCESSORIES[st.session_state.accessory]), "team3d")
    with b:
        st.markdown("#### Leaderboard")
        st.dataframe(pd.DataFrame([dict(Rank=i + 1, Team=n, Points=s) for i, (n, s) in enumerate(teams)]), hide_index=True)
        names = [n for n, _ in teams]
        i = names.index("Root Squad (you)")
        st.info("You are leading. Share a tip with your team! 🌟" if i == 0
                else f"Only {teams[i - 1][1] - teams[i][1]} points to catch {teams[i - 1][0]}. You've got this.")
        st.caption("We show encouragement beside ranks, not rank alone, to avoid leaderboard anxiety.")


def tab_rewards():
    p = st.session_state.points
    h3d("Rewards and recognition")
    cols = st.columns(len(BADGES))
    for col, (ico, name, need) in zip(cols, BADGES):
        with col.container(border=True):
            st.markdown(f"<div style='font-size:40px;text-align:center;{'' if p >= need else 'filter:grayscale(1);opacity:.4'}'>{ico}</div>", unsafe_allow_html=True)
            st.caption(f"**{name}**  \n{'Unlocked' if p >= need else f'{need} pts'}")
    st.markdown("#### Eco-discount")
    if p >= 100:
        if st.button("Claim 10% off at Sprout Cafe 🎟️") or st.session_state.claimed:
            st.session_state.claimed = True
            st.success("Your code: GREEN10 (demo only)")
    else:
        st.progress(p / 100, text=f"{100 - p} points until your eco-discount unlocks")
    st.markdown("#### Avatar accessories")
    st.write("Pick a blossom colour on the Avatar tab. New accessories unlock as your tree grows.")


def tab_feedback():
    h3d("Test, reflect and iterate")
    st.caption("Structured feedback form for peer testing. Responses stay in this session and can be downloaded.")
    with st.form("fb", clear_on_submit=True):
        who = st.text_input("Tester name (optional)")
        ease = st.slider("How easy was it to complete a challenge?", 1, 5, 4)
        fun = st.slider("How motivating was the avatar growth?", 1, 5, 4)
        anx = st.select_slider("How did the leaderboard make you feel?", ["Anxious", "Neutral", "Motivated"], value="Motivated")
        txt = st.text_area("What should we change?")
        if st.form_submit_button("Send feedback"):
            st.session_state.feedback.append(dict(Tester=who or "Anonymous", Ease=ease, Motivation=fun, Leaderboard=anx, Comment=txt))
            st.toast("Thanks! Feedback saved.", icon="💚")
    if st.session_state.feedback:
        df = pd.DataFrame(st.session_state.feedback)
        st.dataframe(df, hide_index=True)
        st.download_button("Download feedback CSV", df.to_csv(index=False), "greenwall_feedback.csv", "text/csv")
    with st.expander("Ethics and accessibility checklist"):
        st.markdown("- **Fairness:** indoor challenges are included for users without outdoor access.\n"
                    "- **Privacy:** proof photos are kept only in this session and never shared.\n"
                    "- **Wellbeing:** missed days never reduce avatar health.\n"
                    "- **Accessibility:** data is shown as text as well as 3D, and motion respects reduced-motion settings.")


# ----------------------------------------------------------------------------------------------
# ECO SCORE, 3D TEXT HEADINGS, 3D BAR / SPIN HELPERS
# ----------------------------------------------------------------------------------------------
RANKS = [(0, "Eco Rookie 🌱"), (100, "Leaf Scout 🍃"), (250, "Green Guardian 🌿"), (450, "Forest Hero 🌳"), (700, "Planet Champion 🌍")]


def eco_parts():
    s = st.session_state
    return [("Tasks", len(s.done) * 40, 240, "leaf"), ("Points", min(300, s.points * 2), 300, "fruit"),
            ("Garden", sum(round(p["grow"] * 30) for p in s.plants), 480, "water"), ("Game", min(300, s.game_leaves * 8), 300, "accent")]


def eco_total():
    return int(min(1000, sum(v for _, v, _, _ in eco_parts())))


def eco_rank():
    t = eco_total()
    return [r for lo, r in RANKS if t >= lo][-1]


def h3d(text, level=2):
    """Heading whose every letter is a separate 3D-extruded, animated element."""
    spans = "".join(f'<span class="l" style="--i:{i}">{"&nbsp;" if c == " " else html.escape(c)}</span>' for i, c in enumerate(text))
    st.markdown(f'<h{level} class="h3d">{spans}</h{level}>', unsafe_allow_html=True)


def spin(fig, r=2.2, z=.9, n=36):
    """Adds a 'Spin 360' button: camera orbits the whole 3D scene."""
    fig.frames = [go.Frame(layout=go.Layout(scene=dict(camera=dict(eye=dict(x=r * np.cos(a), y=r * np.sin(a), z=z)))), name=f"s{i}")
                  for i, a in enumerate(np.linspace(0, 2 * np.pi, n, endpoint=False))]
    fig.update_layout(updatemenus=[dict(type="buttons", x=.02, y=.98, showactive=False, bgcolor="#b7e07a", font=dict(color="#06130c"),
                                        buttons=[dict(label="⟳ Spin 360°", method="animate",
                                                      args=[None, dict(frame=dict(duration=60, redraw=True), fromcurrent=True, transition=dict(duration=0))])])])
    return fig


def _wire(x, y, z, dx, dy, dz):
    c = [(x + i * dx, y + j * dy, z + k * dz) for k in (0, 1) for j in (0, 1) for i in (0, 1)]
    xs, ys, zs = [], [], []
    for a, b in [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]:
        xs += [c[a][0], c[b][0], None]
        ys += [c[a][1], c[b][1], None]
        zs += [c[a][2], c[b][2], None]
    return xs, ys, zs


def bars3d_figure(items, accent, height=430, big=None):
    """3D bar chart with ghost wire-frames at the maximum and 3D text labels. items = (label, value, max, colour-key)."""
    S, n = Scene(), len(items)
    wx, wy, wz, tx, ty, tz, tt = [], [], [], [], [], [], []
    for i, (label, val, mx, key) in enumerate(items):
        x = i * 2.6 - (n - 1) * 1.3
        h = max(.15, 6 * min(1, val / mx))
        S.box(key, x - .8, -.8, 0, 1.6, 1.6, h)
        a, b, c = _wire(x - .8, -.8, 0, 1.6, 1.6, 6)
        wx, wy, wz = wx + a, wy + b, wz + c
        tx.append(x)
        ty.append(0)
        tz.append(h + .7)
        tt.append(f"<b>{label}</b><br>{val:g}")
    fig = go.Figure(S.traces({"accent": accent}))
    fig.add_trace(go.Scatter3d(x=wx, y=wy, z=wz, mode="lines", line=dict(color="rgba(183,224,122,.35)", width=2), hoverinfo="skip"))
    fig.add_trace(go.Scatter3d(x=tx, y=ty, z=tz, mode="text", text=tt, textfont=dict(color="#eaf6e4", size=14), hoverinfo="skip"))
    if big:
        fig.add_trace(go.Scatter3d(x=[0], y=[0], z=[8.6], mode="text", text=[big], textfont=dict(color="#b7e07a", size=22), hoverinfo="skip"))
    layout3d(fig, eye=(1.7, -2.0, .9), height=height, zr=(-1, 10), xr=(-6, 6))
    return spin(fig, 2.6, .9)


def eco_figure():
    return bars3d_figure([(l, v, m, k) for l, v, m, k in eco_parts()], ACCESSORIES[st.session_state.accessory],
                         big=f"ECO SCORE {eco_total()} · {eco_rank()}")


def cat_items():
    tot = {c: 0 for c in CATS}
    for c in CHALLENGES:
        if c["id"] in st.session_state.done:
            tot[c["cat"]] += c["pts"]
    keys = ["leaf", "stone", "water", "fruit", "accent"]
    return [(c, tot[c], 60, keys[i]) for i, c in enumerate(CATS)]


GAME_HTML = r'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>
html,body{margin:0;background:#06130c;font-family:system-ui,sans-serif;color:#eaf6e4;overflow:hidden}
#w{max-width:900px;margin:0 auto;padding:6px}
canvas{width:100%;display:block;border-radius:16px;border:2px solid #b7e07a;background:#0a2a1a;outline:none;touch-action:none}
.pad{display:flex;gap:10px;justify-content:center;margin-top:10px}
.pad button{flex:1;max-width:170px;padding:12px;font:700 18px system-ui;border:0;border-radius:14px;background:#b7e07a;color:#06130c;box-shadow:0 6px 0 #5a8a2a,0 12px 16px rgba(0,0,0,.4);cursor:pointer;transition:transform .08s}
.pad button:active{transform:translateY(5px);box-shadow:0 1px 0 #5a8a2a}
p{text-align:center;font-size:13px;color:#a4c4ad;margin:8px 0}
</style></head><body><div id="w"><canvas id="c" width="900" height="400" tabindex="0" aria-label="Eco Runner 3D game"></canvas>
<div class="pad"><button id="bl">◀ Left</button><button id="bj">⤒ Jump</button><button id="br">Right ▶</button></div>
<p>Space / ↑ jump · ← → change lane · swipe or tap on touch screens · collect 🍃 leaves, dodge trash, hop tires, avoid smog walls. Fully offline.</p></div>
<script>
(function(){
var cv=document.getElementById('c'),g=cv.getContext('2d'),W=900,H=400,CX=W/2,HY=150,CAMY=2.6,F=470,CZ=-6,LANES=[-3.2,0,3.2];
var FACTS=['Recycling one can saves enough energy to run a TV for 3 hours.','Trees cool cities by up to 5°C.','Plastic bottles can take 450 years to break down.','Walking to school avoids about 0.2 kg of CO2 per km.'];
var best=0,S;try{best=+localStorage.getItem('gwbest')||0}catch(e){}
function mkTree(z){return{x:(Math.random()<.5?-1:1)*(9+Math.random()*9),z:z,h:2+Math.random()*3}}
function reset(){S={st:'ready',t:0,dist:0,speed:16,lane:1,px:0,py:0,vy:0,leaves:0,obs:[],col:[],sc:[],next:20,flash:0,fact:''};for(var i=0;i<14;i++)S.sc.push(mkTree(i*7+4))}
function P(x,y,z){var d=z-CZ;if(d<.5)d=.5;var s=F/d;return[CX+x*s,HY+(CAMY-y)*s,s]}
function fade(z){var a=1-z/95;return a<0?0:a>1?1:a}
function box(x,y,z,w,h,d,c,top,side){
 if(z+d<CZ+.6)return;var x0=x-w/2,x1=x+w/2,y1=y+h,z1=z+d;
 var a=P(x0,y,z),b=P(x1,y,z),c1=P(x1,y1,z),d1=P(x0,y1,z),e=P(x0,y1,z1),f=P(x1,y1,z1),gg=P(x1,y,z1),hh=P(x0,y,z1);
 g.globalAlpha=fade(z);g.fillStyle=side;g.beginPath();
 if(x>0){g.moveTo(a[0],a[1]);g.lineTo(d1[0],d1[1]);g.lineTo(e[0],e[1]);g.lineTo(hh[0],hh[1])}else{g.moveTo(b[0],b[1]);g.lineTo(c1[0],c1[1]);g.lineTo(f[0],f[1]);g.lineTo(gg[0],gg[1])}
 g.fill();
 if(CAMY>y1){g.fillStyle=top;g.beginPath();g.moveTo(d1[0],d1[1]);g.lineTo(c1[0],c1[1]);g.lineTo(f[0],f[1]);g.lineTo(e[0],e[1]);g.fill()}
 g.fillStyle=c;g.fillRect(a[0],c1[1],b[0]-a[0],a[1]-c1[1]);g.globalAlpha=1}
function ob(l,z,k){var T={trash:[2,1.3,1.6,'#6f6a55','#8a8470','#4a4636'],tire:[1.8,.9,1.8,'#2a2a2a','#444','#1a1a1a'],wall:[2.6,3.4,1.2,'#5a4a6a','#7a6a8a','#3a2a4a']}[k];
 return{x:LANES[l],z:z,w:T[0],h:T[1],d:T[2],c:T[3],t:T[4],s:T[5],k:k}}
function spawn(){var z=95,r=Math.random(),l=Math.floor(Math.random()*3),i;
 if(r<.5){S.obs.push(ob(l,z,'trash'));if(Math.random()<.5)S.obs.push(ob((l+1+Math.floor(Math.random()*2))%3,z,'tire'))}
 else if(r<.72){for(i=0;i<3;i++)if(i!==l)S.obs.push(ob(i,z,'wall'))}
 else for(i=0;i<6;i++)S.col.push({x:LANES[l],z:z+i*2.6,y:i%2?1.6:.6});
 if(Math.random()<.5){var l3=Math.floor(Math.random()*3);for(i=0;i<4;i++)S.col.push({x:LANES[l3],z:z+8+i*2.4,y:.7})}}
function score(){return Math.floor(S.dist/4)+S.leaves*10}
function die(){S.st='over';S.fact=FACTS[Math.floor(Math.random()*FACTS.length)];var sc=score();if(sc>best){best=sc;try{localStorage.setItem('gwbest',best)}catch(e){}}}
function step(dt){if(S.st!=='run')return;S.t+=dt;S.speed=Math.min(42,16+S.t*.45);var v=S.speed*dt;S.dist+=v;
 S.px+=(LANES[S.lane]-S.px)*Math.min(1,dt*14);S.vy-=44*dt;S.py+=S.vy*dt;if(S.py<=0){S.py=0;S.vy=0}
 S.obs.forEach(function(o){o.z-=v});S.col.forEach(function(c){c.z-=v});S.sc.forEach(function(s){s.z-=v;if(s.z<-5){var n=mkTree(s.z+98);s.x=n.x;s.h=n.h;s.z=n.z}});
 S.next-=v;if(S.next<=0){spawn();S.next=16+Math.random()*16-Math.min(8,S.t*.1)}
 S.obs=S.obs.filter(function(o){return o.z+o.d>-6});S.col=S.col.filter(function(c){return c.z>-6&&!c.got});
 S.obs.forEach(function(o){if(Math.abs(o.x-S.px)<o.w/2+.45&&o.z<.5&&o.z+o.d>-.5&&S.py<o.h-.1)die()});
 S.col.forEach(function(c){if(Math.abs(c.x-S.px)<1&&c.z<.8&&c.z>-.8&&S.py+1.2>c.y&&S.py<c.y+.8){c.got=1;S.leaves++;S.flash=.15}});
 if(S.flash>0)S.flash-=dt}
function mix(a,b,t){return a.map(function(v,i){return Math.round(v+(b[i]-v)*t)})}
function rgb(c){return 'rgb('+c.join(',')+')'}
function t3(s,x,y,sz,col,al){g.font='800 '+sz+'px system-ui,sans-serif';g.textAlign=al||'left';for(var i=7;i>0;i--){g.fillStyle='rgba(8,48,24,'+(.95-i*.1)+')';g.fillText(s,x+i*.9,y+i*.9)}g.fillStyle=col;g.fillText(s,x,y)}
function tree(s){box(s.x,0,s.z,.5,s.h*.4,.5,'#5a3a22','#7a5230','#3a2412');box(s.x,s.h*.4,s.z-.85,2.2,s.h*.7,2.2,'#2f8a3a','#5fc24a','#1f6a2a')}
function leaf(c){var T=performance.now()/1000,p=P(c.x,c.y+.4,c.z),s=p[2]*.45,w=s*Math.abs(Math.cos(T*4+c.z));g.globalAlpha=fade(c.z);g.fillStyle='#8be05a';g.strokeStyle='#d8ff9a';g.beginPath();g.moveTo(p[0],p[1]-s);g.lineTo(p[0]+w,p[1]);g.lineTo(p[0],p[1]+s);g.lineTo(p[0]-w,p[1]);g.closePath();g.fill();g.stroke();g.globalAlpha=1}
function player(){var bob=S.py>0?0:Math.abs(Math.sin(S.t*18))*.08,y=S.py+bob,x=S.px,sh=P(x,0,0);
 g.fillStyle='rgba(0,0,0,.35)';g.beginPath();g.ellipse(sh[0],sh[1],sh[2]*.7*(1-Math.min(.5,S.py/6)),sh[2]*.2,0,0,6.3);g.fill();
 box(x,y,-.5,1.1,.7,1,'#c58b5a','#e0a572','#8a5a36');box(x,y+.7,-.35,.8,.9,.7,'#4fb04a','#7bd35a','#2f7a35');box(x,y+1.6,-.4,1,.6,.8,'#b7e07a','#d8ff9a','#8ab050');
 [-.25,.25].forEach(function(dx){var e=P(x+dx,y+1.95,-.41);g.fillStyle='#0a2a1a';g.fillRect(e[0]-e[2]*.07,e[1]-e[2]*.07,e[2]*.14,e[2]*.14)});
 box(x-.1,y+2.2,-.2,.25,.4,.25,'#ff8fb1','#ffc0d4','#d06a8a')}
function draw(){
 var ph=(Math.sin(S.dist/260)+1)/2,sk=g.createLinearGradient(0,0,0,HY);sk.addColorStop(0,rgb(mix([79,179,232],[26,16,64],ph)));sk.addColorStop(1,rgb(mix([191,233,255],[255,154,92],ph)));
 g.fillStyle=sk;g.fillRect(0,0,W,HY+2);g.fillStyle='rgba(255,240,170,.95)';g.beginPath();g.arc(CX+Math.sin(S.dist/500)*260,HY-40-ph*18,26,0,6.3);g.fill();
 var gr=g.createLinearGradient(0,HY,0,H);gr.addColorStop(0,'#3f9a4a');gr.addColorStop(1,'#12441f');g.fillStyle=gr;g.fillRect(0,HY,W,H-HY);
 var a=P(-5,0,CZ+.6),b=P(5,0,CZ+.6),c=P(5,0,110),d=P(-5,0,110);g.fillStyle='#8a6a48';g.beginPath();g.moveTo(a[0],a[1]);g.lineTo(b[0],b[1]);g.lineTo(c[0],c[1]);g.lineTo(d[0],d[1]);g.fill();
 g.fillStyle='rgba(255,255,255,.55)';var off=S.dist%6;
 [-1.6,1.6].forEach(function(x){for(var z=-off;z<100;z+=6){var z0=Math.max(z,CZ+.7),z1=z+3;if(z1<=z0)continue;var p1=P(x-.08,0,z0),p2=P(x+.08,0,z0),p3=P(x+.08,0,z1),p4=P(x-.08,0,z1);g.beginPath();g.moveTo(p1[0],p1[1]);g.lineTo(p2[0],p2[1]);g.lineTo(p3[0],p3[1]);g.lineTo(p4[0],p4[1]);g.fill()}});
 var L=[];S.sc.forEach(function(s){L.push({z:s.z,f:function(){tree(s)}})});S.obs.forEach(function(o){L.push({z:o.z+o.d,f:function(){box(o.x,0,o.z,o.w,o.h,o.d,o.c,o.t,o.s)}})});
 S.col.forEach(function(k){L.push({z:k.z,f:function(){leaf(k)}})});L.push({z:0,f:player});L.sort(function(p,q){return q.z-p.z});L.forEach(function(i){i.f()});
 if(S.flash>0){g.fillStyle='rgba(183,224,122,'+S.flash+')';g.fillRect(0,0,W,H)}
 t3('ECO SCORE '+score(),20,36,24,'#eaffd0');t3('🍃 '+S.leaves,20,68,22,'#b7e07a');t3('BEST '+best,W-20,36,22,'#7fd1e0','right');
 var T=performance.now()/1000;
 if(S.st!=='run'){g.fillStyle='rgba(6,19,12,.55)';g.fillRect(0,0,W,H);g.save();g.translate(CX,150);g.rotate(Math.sin(T*1.5)*.03);
  t3(S.st==='ready'?'ECO RUNNER':'GAME OVER',0,0,60,'#b7e07a','center');g.restore();
  t3(S.st==='ready'?'Press SPACE or tap to start':'Leaves: '+S.leaves+'  ·  Score: '+score()+'  (press SPACE to retry)',CX,215,22,'#ffffff','center');
  if(S.fact)t3(S.fact,CX,265,16,'#d8ffb0','center')}}
var last=performance.now();
function loop(n){var dt=Math.min(.05,(n-last)/1000);last=n;step(dt);draw();requestAnimationFrame(loop)}
function start(){reset();S.st='run'}
function jump(){if(S.st!=='run'){start();return}if(S.py===0)S.vy=15}
function mv(d){if(S.st==='run')S.lane=Math.max(0,Math.min(2,S.lane+d))}
window.addEventListener('keydown',function(e){var k=e.key;if(k===' '||k==='ArrowUp'||k==='w'){e.preventDefault();jump()}else if(k==='ArrowLeft'||k==='a'){e.preventDefault();mv(-1)}else if(k==='ArrowRight'||k==='d'){e.preventDefault();mv(1)}});
document.getElementById('bl').onclick=function(){mv(-1)};document.getElementById('br').onclick=function(){mv(1)};document.getElementById('bj').onclick=jump;
var tx=0,ty=0;cv.addEventListener('touchstart',function(e){tx=e.touches[0].clientX;ty=e.touches[0].clientY},{passive:true});
cv.addEventListener('touchend',function(e){var dx=e.changedTouches[0].clientX-tx,dy=e.changedTouches[0].clientY-ty;if(Math.abs(dx)>30&&Math.abs(dx)>Math.abs(dy))mv(dx>0?1:-1);else jump()});
cv.addEventListener('mousedown',function(){cv.focus();if(S.st!=='run')jump()});
reset();requestAnimationFrame(loop);
})();
</script></body></html>
'''


def tab_game():
    h3d("Eco Runner", 2)
    st.caption("A 3D endless runner like the offline dino game: jump trash and tires, dodge smog walls, collect leaves. Works with no internet.")
    components.html(GAME_HTML, height=580)
    a, b = st.columns(2)
    with a:
        with st.container(border=True):
            st.markdown("#### Convert leaves to eco-points")
            n = st.number_input("Leaves collected in your last run", 0, 40, 0)
            left = 200 - st.session_state.game_pts
            if st.button("Convert 🍃 → points", disabled=left <= 0 or n == 0):
                gain = min(n * 2, left)
                st.session_state.points += gain
                st.session_state.game_pts += gain
                st.session_state.game_leaves += n
                st.toast(f"+{gain} eco-points from the game!", icon="🍃")
                st.rerun()
            st.caption(f"2 points per leaf. Game bonus used: {st.session_state.game_pts}/200 (honour system for this prototype).")
    with b:
        with st.container(border=True):
            st.markdown("#### Play it anywhere")
            st.download_button("Download offline game (.html)", GAME_HTML, "eco_runner.html", "text/html")
            st.caption("Open the file in any browser. No internet or Streamlit needed.")
    show(eco_figure(), "eco_game")


# ----------------------------------------------------------------------------------------------
# SPROUT - offline 3D eco-assistant (rule-based, no API key). Opens from the floating 3D bot.
# ----------------------------------------------------------------------------------------------
SPROUT_GREETING = ("Hi, I'm **Sprout** 🌱 your eco-companion. Ask me how points work, what your tree needs next, "
                   "how the AR garden works, or what to do today.")
SPROUT_QUICK = ["How do I earn points?", "What stage is my tree?", "What should I do today?",
                "How does the AR garden work?", "Which badge is next?", "Is my data private?"]


def _left_tasks():
    return [c for c in CHALLENGES if c["id"] not in st.session_state.done]


def _a_points():
    p = st.session_state.points
    return ("Complete a challenge and submit a photo or note as proof. Easy tasks give 10 points, medium 25 to 30 and hard 45 to 60. "
            f"You have **{p} points** and {len(_left_tasks())} challenges left.")


def _a_stage():
    p, s = st.session_state.points, stage_of(st.session_state.points)
    nxt = [20, 50, 100, 150]
    tail = "You reached the full canopy! 🌳" if s == 4 else f"**{nxt[s] - p} more points** to reach {STAGES[s + 1]}."
    return f"Your tree is a **{STAGES[s]}** with {p} points and {health(p):.0f}% health. {tail}"


def _a_today():
    left = _left_tasks()
    if not left:
        return "You finished every challenge. Try planting a new seed in the AR garden! 🌸"
    c = min(left, key=lambda c: c["pts"])
    return f"Try **{c['icon']} {c['title']}** ({c['level']}, {c['pts']} points). {c['desc']}"


def _a_badge():
    p = st.session_state.points
    nxt = next((b for b in BADGES if p < b[2]), None)
    return "You unlocked every badge. Legend status! 🏆" if not nxt else f"Next badge: **{nxt[0]} {nxt[1]}** at {nxt[2]} points ({nxt[2] - p} to go)."


def _a_ar():
    return ("Open **AR Garden**, choose a plot, pick a seed and press *Plant*. Each watering adds 25% growth. "
            f"You have {len(st.session_state.plants)} plants. It is a simulated AR scene, not real camera AR.")


def _a_team():
    return ("Your team **Root Squad** adds your points to the weekly mission. The leaderboard shows encouragement next to ranks, "
            "so you never feel pushed by rank alone.")


def _a_privacy():
    return ("Your photos and notes stay only in this browser session and are never shared. Missed days never reduce your avatar's health, "
            "and indoor challenges keep the app fair for everyone.")


def _a_impact():
    return f"Your estimated impact is **{st.session_state.points * .12:.1f} kg of CO2 avoided**. It is a simple guide (0.12 kg per point), not a scientific measure."


def _a_fact():
    return "🌍 " + random.choice(FACTS)


def _a_help():
    return "Pages: **Avatar** (3D tree), **Challenges**, **Dashboard** (gauges and 3D landscape), **AR Garden**, **Teams**, **Rewards**, **Feedback**."


SPROUT_INTENTS = [
    (("hello", "hi ", "hey"), lambda: "Hello! 🌿 What would you like to know?"),
    (("badge", "reward", "discount", "unlock"), _a_badge),
    (("stage", "tree", "avatar", "grow", "health"), _a_stage),
    (("ar ", "garden", "plant", "water", "seed"), _a_ar),
    (("team", "leader", "mission", "rank"), _a_team),
    (("private", "privacy", "data", "photo", "safe", "ethic"), _a_privacy),
    (("today", "suggest", "next task", "what should", "challenge"), _a_today),
    (("co2", "impact", "carbon"), _a_impact),
    (("fact", "did you know"), _a_fact),
    (("page", "where", "navigate", "help", "feedback", "test"), _a_help),
    (("eco score", "rank", "level", "title"), lambda: f"Your **eco score is {eco_total()}** ({eco_rank()}). It adds tasks, points, garden growth and game leaves, out of 1000."),
    (("game", "runner", "dino", "play", "offline"), lambda: "Open **Eco Runner**: jump trash and tires, change lanes to dodge smog walls, collect leaves. Convert leaves to eco-points under the game. You can also download it and play offline."),
    (("point", "earn", "score"), _a_points),
]


def sprout_reply(question):
    q = f" {question.lower()} "
    for keys, fn in SPROUT_INTENTS:
        if any(k in q for k in keys):
            return fn()
    return "I can help with points, your tree's stage, badges, the AR garden, teams, privacy and today's task. Try one of the quick questions! 🌱"


def _stream(text):
    for w in text.split(" "):
        yield w + " "
        time.sleep(.02)


def _sprout_panel():
    hist = st.session_state.setdefault("chat", [{"role": "assistant", "content": SPROUT_GREETING}])
    box = st.container(height=300)
    pending = None
    cols = st.columns(3)
    for i, label in enumerate(SPROUT_QUICK):
        if cols[i % 3].button(label, key=f"sq{i}"):
            pending = label
    with st.form("sprout_form", clear_on_submit=True):
        typed = st.text_input("Ask Sprout", placeholder="Ask anything about GreenWall...", label_visibility="collapsed")
        sent = st.form_submit_button("Send to Sprout")
    if st.button("Clear conversation", key="sclear"):
        st.session_state["chat"] = hist = [{"role": "assistant", "content": SPROUT_GREETING}]
        pending, sent = None, False
    question = pending or (typed.strip() if sent and typed.strip() else None)
    with box:
        for m in hist:
            with st.chat_message(m["role"], avatar="🌱" if m["role"] == "assistant" else None):
                st.markdown(m["content"])
        if question:
            hist.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)
            reply = sprout_reply(question)
            with st.chat_message("assistant", avatar="🌱"):
                st.write_stream(_stream(reply))
            hist.append({"role": "assistant", "content": reply})


if hasattr(st, "dialog"):
    @st.dialog("Sprout · your 3D eco-assistant", width="large")
    def sprout_dialog():
        _sprout_panel()
else:
    def sprout_dialog():
        with st.sidebar.expander("Sprout · ask me anything", expanded=True):
            _sprout_panel()


GW_JS = r'''(function () {
  var W = window.parent || window, D = W.document;
  var REDUCE = W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches, SP = REDUCE ? 0.15 : 1;
  var S = { px: 0, py: 0, hover: false, scroll: 0 };
  function el(id) { var e = D.createElement('div'); e.id = id; D.body.appendChild(e); return e; }
  var prog = el('gw-progress'), glow = el('gw-cursor'), bg = el('gw-bg');

  D.addEventListener('pointermove', function (e) {
    S.px = e.clientX / W.innerWidth - 0.5; S.py = e.clientY / W.innerHeight - 0.5;
    glow.style.transform = 'translate(' + (e.clientX - 170) + 'px,' + (e.clientY - 170) + 'px)';
  });
  D.addEventListener('scroll', function (e) {
    var t = (e.target && e.target.scrollHeight) ? e.target : D.documentElement, m = t.scrollHeight - t.clientHeight;
    if (m > 40) { S.scroll = t.scrollTop / m; prog.style.transform = 'scaleX(' + S.scroll + ')'; }
  }, true);

  /* ---------- full-page 3D background: falling leaves, god-rays, torus-knot, fireflies ---------- */
  function initBG(T) {
    var r = new T.WebGLRenderer({ antialias: true, alpha: true });
    r.setPixelRatio(Math.min(W.devicePixelRatio || 1, 1.5)); r.setSize(W.innerWidth, W.innerHeight); bg.appendChild(r.domElement);
    var sc = new T.Scene(); sc.fog = new T.FogExp2(0x06130c, 0.035);
    var cam = new T.PerspectiveCamera(60, W.innerWidth / W.innerHeight, 0.1, 100); cam.position.z = 14;
    sc.add(new T.HemisphereLight(0xd8fff0, 0x10301c, 1));
    var dl = new T.DirectionalLight(0xfff0b8, 1.2); dl.position.set(5, 10, 8); sc.add(dl);
    var sh = new T.Shape(); sh.moveTo(0, 0); sh.quadraticCurveTo(0.6, 0.5, 0, 1.4); sh.quadraticCurveTo(-0.6, 0.5, 0, 0);
    var lg = new T.ShapeGeometry(sh), cols = [0x5fc24a, 0x3f9a4a, 0x9be564, 0xff8fb1, 0x7fd1e0], leaves = [], i;
    for (i = 0; i < 110; i++) {
      var m = new T.Mesh(lg, new T.MeshStandardMaterial({ color: cols[i % 5], side: T.DoubleSide, emissive: 0x0a2a10, roughness: 0.6 }));
      var s = 0.5 + Math.random() * 1.1; m.scale.set(s, s, s);
      m.position.set((Math.random() - 0.5) * 34, (Math.random() - 0.5) * 22, (Math.random() - 0.5) * 16 - 4);
      m.userData = { v: 0.004 + Math.random() * 0.012, sp: Math.random() * 0.02 + 0.004, ph: Math.random() * 6.28 };
      sc.add(m); leaves.push(m);
    }
    var ring = new T.Mesh(new T.TorusKnotGeometry(4.5, 0.08, 200, 10, 2, 3), new T.MeshBasicMaterial({ color: 0xb7e07a, wireframe: true, transparent: true, opacity: 0.18 }));
    ring.position.set(7, 0, -8); sc.add(ring);
    var rays = [];
    for (i = 0; i < 5; i++) {
      var c = new T.Mesh(new T.ConeGeometry(2 + i * 0.4, 26, 24, 1, true), new T.MeshBasicMaterial({ color: 0xfff0a8, transparent: true, opacity: 0.04, blending: T.AdditiveBlending, side: T.DoubleSide, depthWrite: false }));
      c.position.set(-12 + i * 1.5, 8, -10); c.rotation.z = 0.5 + i * 0.06; sc.add(c); rays.push(c);
    }
    var N = 300, pa = new Float32Array(N * 3);
    for (i = 0; i < N * 3; i++) pa[i] = (Math.random() - 0.5) * (i % 3 === 1 ? 24 : 40);
    var pg = new T.BufferGeometry(); pg.setAttribute('position', new T.BufferAttribute(pa, 3));
    sc.add(new T.Points(pg, new T.PointsMaterial({ color: 0xd8ff8a, size: 0.09, transparent: true, opacity: 0.85, blending: T.AdditiveBlending, depthWrite: false })));
    var clk = new T.Clock();
    function frame() {
      W.requestAnimationFrame(frame); var t = clk.getElapsedTime() * SP;
      leaves.forEach(function (m) {
        var u = m.userData; m.position.y -= u.v * SP; m.position.x += Math.sin(t + u.ph) * 0.006 * SP;
        m.rotation.x += u.sp * SP; m.rotation.y += u.sp * 0.8 * SP;
        if (m.position.y < -12) { m.position.y = 12; m.position.x = (Math.random() - 0.5) * 34; }
      });
      ring.rotation.x = t * 0.1 + S.scroll * 4; ring.rotation.y = t * 0.13;
      rays.forEach(function (c, k) { c.material.opacity = 0.03 + 0.025 * Math.sin(t * 0.6 + k); });
      var a = pg.attributes.position;
      for (var k = 0; k < N; k++) { a.array[k * 3 + 1] += 0.004 * SP; if (a.array[k * 3 + 1] > 12) a.array[k * 3 + 1] = -12; }
      a.needsUpdate = true;
      cam.position.x += (S.px * 3 - cam.position.x) * 0.04; cam.position.y += (-S.py * 2 - cam.position.y) * 0.04;
      cam.lookAt(0, 0, 0); r.render(sc, cam);
    }
    frame();
    W.addEventListener('resize', function () { r.setSize(W.innerWidth, W.innerHeight); cam.aspect = W.innerWidth / W.innerHeight; cam.updateProjectionMatrix(); });
  }

  /* ---------- floating 3D Sprout-bot (plant-pot robot) that opens the chat dialog ---------- */
  function openBot() {
    var b = D.querySelector('.st-key-bot_launch button') || D.querySelector('.st-key-bot_launch_sidebar button');
    if (b) b.click();
  }
  function initBot(T) {
    var wrap = el('gw-bot'); wrap.setAttribute('role', 'button'); wrap.setAttribute('tabindex', '0'); wrap.setAttribute('aria-label', 'Ask Sprout, the eco assistant');
    wrap.innerHTML = '<div class="gw-bubble">Hi! Ask me anything 🌱</div><canvas width="260" height="320"></canvas>';
    var r = new T.WebGLRenderer({ canvas: wrap.querySelector('canvas'), alpha: true, antialias: true });
    r.setPixelRatio(2); r.setSize(130, 160, false);
    var sc = new T.Scene(), cam = new T.PerspectiveCamera(35, 130 / 160, 0.1, 50); cam.position.set(0, 0.6, 7.2);
    sc.add(new T.HemisphereLight(0xffffff, 0x2a4a2a, 1.2));
    var dl = new T.DirectionalLight(0xffffff, 1); dl.position.set(3, 5, 6); sc.add(dl);
    function M(c) { return new T.MeshStandardMaterial({ color: c, roughness: 0.4, metalness: 0.1, side: T.DoubleSide }); }
    var bot = new T.Group(); sc.add(bot);
    var pot = new T.Mesh(new T.CylinderGeometry(0.75, 0.55, 0.7, 20), M(0xc58b5a)); pot.position.y = -1.5; bot.add(pot);
    var body = new T.Mesh(new T.SphereGeometry(0.8, 24, 18), M(0x4fb04a)); body.scale.set(1, 1.05, 1); body.position.y = -0.5; bot.add(body);
    var head = new T.Group(); head.position.y = 0.75; bot.add(head);
    head.add(new T.Mesh(new T.SphereGeometry(0.7, 24, 18), M(0xb7e07a)));
    var vis = new T.Mesh(new T.SphereGeometry(0.55, 20, 14), M(0x0a2a1a)); vis.scale.set(1, 0.7, 0.55); vis.position.z = 0.5; head.add(vis);
    var eyes = [-0.2, 0.2].map(function (x) {
      var e = new T.Mesh(new T.SphereGeometry(0.09, 12, 10), new T.MeshBasicMaterial({ color: 0x7fffd4 })); e.position.set(x, 0, 0.52); vis.add(e); return e;
    });
    var stem = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 0.5, 8), M(0x3f9a4a)); stem.position.y = 0.95; head.add(stem);
    var sh = new T.Shape(); sh.moveTo(0, 0); sh.quadraticCurveTo(0.5, 0.4, 0, 1); sh.quadraticCurveTo(-0.5, 0.4, 0, 0);
    [0.8, -0.8].forEach(function (a) { var l = new T.Mesh(new T.ShapeGeometry(sh), M(0xff8fb1)); l.scale.set(0.6, 0.6, 0.6); l.position.y = 1.15; l.rotation.z = a; head.add(l); });
    var arm = new T.Group(); arm.position.set(0.85, -0.3, 0); bot.add(arm);
    var seg = new T.Mesh(new T.CylinderGeometry(0.09, 0.09, 0.7, 10), M(0x3f9a4a)); seg.position.y = -0.35; arm.add(seg);
    var hand = new T.Mesh(new T.SphereGeometry(0.14, 12, 10), M(0xb7e07a)); hand.position.y = -0.72; arm.add(hand);
    var clk = new T.Clock();
    (function loop() {
      W.requestAnimationFrame(loop); if (!wrap.isConnected) return;
      var t = clk.getElapsedTime() * SP;
      bot.position.y = Math.sin(t * 2) * 0.08; head.rotation.y = S.px * 0.9; head.rotation.x = S.py * 0.5;
      arm.rotation.z = S.hover ? 2.3 + Math.sin(t * 10) * 0.5 : 0.5 + Math.sin(t * 2) * 0.05;
      var bl = (t % 3.8) < 0.13 ? 0.1 : 1; eyes.forEach(function (e) { e.scale.y = bl; });
      r.render(sc, cam);
    })();
    wrap.addEventListener('click', openBot);
    wrap.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openBot(); } });
    wrap.addEventListener('pointerenter', function () { S.hover = true; wrap.classList.add('gw-show'); });
    wrap.addEventListener('pointerleave', function () { S.hover = false; wrap.classList.remove('gw-show'); });
    W.setTimeout(function () { wrap.classList.add('gw-show'); }, 1800);
    W.setTimeout(function () { if (!S.hover) wrap.classList.remove('gw-show'); }, 11000);
  }

  /* ---------- 3D tilt on cards, metrics, hero and buttons (event delegation survives Streamlit reruns) ---------- */
  var SEL = '[data-testid="stMetric"],div[data-testid="stVerticalBlockBorderWrapper"],.hero,.stButton>button,.stDownloadButton>button';
  D.addEventListener('pointermove', function (e) {
    var t = e.target.closest ? e.target.closest(SEL) : null;
    if (S.tt && S.tt !== t) { S.tt.style.transform = ''; S.tt = null; }
    if (!t || REDUCE) return;
    var r = t.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
    t.style.transform = 'perspective(800px) rotateY(' + (x * 9) + 'deg) rotateX(' + (-y * 9) + 'deg) translateZ(10px)'; S.tt = t;
  });

  function ready() { try { initBG(W.THREE); initBot(W.THREE); } catch (e) { D.body.classList.add('gw-nothree'); } }
  function load(i) {
    var urls = ['https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js', 'https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js'];
    if (W.THREE) { ready(); return; }
    if (i >= urls.length) { D.body.classList.add('gw-nothree'); return; }
    var s = D.createElement('script'); s.src = urls[i];
    s.onload = function () { if (W.THREE) ready(); else load(i + 1); }; s.onerror = function () { load(i + 1); };
    D.head.appendChild(s);
  }
  load(0);
})();
'''


PAGES = {"🏠 Avatar": tab_home, "🎯 Challenges": tab_challenges, "📊 Dashboard": tab_dashboard, "🥽 AR Garden": tab_ar,
         "🎮 Eco Runner": tab_game, "🏆 Teams": tab_teams, "🎁 Rewards": tab_rewards, "🧪 Feedback": tab_feedback}


def hero():
    L = lambda t, o=0: "".join(f'<span class="l" style="--i:{i + o}">{"&nbsp;" if c == " " else c}</span>' for i, c in enumerate(t))
    st.markdown(f"""<div class="hero"><div class="hero-title">{L("Digital ")}<span class="g">{L("GreenWall", 8)}</span></div>
    <div class="hero-sub">Turn small real-world eco actions into a living 3D world. Complete challenges, grow your tree avatar,
    tend an AR garden and climb with your team.</div>
    <span class="hero-tag">3D avatar</span><span class="hero-tag">Daily challenges</span><span class="hero-tag">AR garden</span>
    <span class="hero-tag">Team missions</span><span class="hero-tag">Ask Sprout</span></div>""", unsafe_allow_html=True)


def main():
    init_state()
    components.html("<script>(function(){var P=window.parent;if(P.__gwBooted)return;P.__gwBooted=true;"
                    "var s=P.document.createElement('script');s.textContent=" + json.dumps(GW_JS).replace("</", "<\\/") +
                    ";P.document.head.appendChild(s);})();</script>", height=0)
    with st.sidebar:
        st.markdown('<div class="brand"><div class="sprout">🌱</div><div><div class="brand-name">GreenWall</div>'
                    '<div class="brand-cap">Eco-interaction companion</div></div></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Navigation</div>', unsafe_allow_html=True)
        page = st.radio("Page", list(PAGES), label_visibility="collapsed")
        side_open = st.button("💬 Ask Sprout", key="bot_launch_sidebar")
    sidebar()
    if st.button("Ask Sprout", key="bot_launch") or side_open:
        sprout_dialog()
    hero()
    PAGES[page]()


main()
