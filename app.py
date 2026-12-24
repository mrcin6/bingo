import streamlit as st
from supabase import create_client
from streamlit_autorefresh import st_autorefresh
import random

# ─── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Bingo 🎯",
    page_icon="🎯",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ══ STARFIELD BG ══ */
.stApp {
    background-color: #000018;
    background-image:
        radial-gradient(1px 1px at 10% 15%, #fff, transparent),
        radial-gradient(1px 1px at 25% 5%,  #aaf, transparent),
        radial-gradient(1px 1px at 40% 70%, #fff, transparent),
        radial-gradient(1px 1px at 55% 35%, #ffa, transparent),
        radial-gradient(1px 1px at 70% 85%, #fff, transparent),
        radial-gradient(1px 1px at 85% 20%, #aff, transparent),
        radial-gradient(1px 1px at 95% 50%, #fff, transparent),
        radial-gradient(1px 1px at 15% 90%, #faf, transparent),
        radial-gradient(1px 1px at 60% 10%, #fff, transparent),
        radial-gradient(1px 1px at 33% 55%, #aaf, transparent),
        radial-gradient(1px 1px at 77% 42%, #fff, transparent),
        radial-gradient(1px 1px at 48% 92%, #ffa, transparent);
}

/* CRT scanlines overlay */
.stApp::after {
    content: "";
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background: repeating-linear-gradient(
        0deg,
        transparent,
        transparent 2px,
        rgba(0,0,0,0.08) 2px,
        rgba(0,0,0,0.08) 4px
    );
    pointer-events: none;
    z-index: 9999;
}

/* ══ MAIN CONTAINER ══ */
.block-container {
    padding: 1rem !important;
    max-width: 540px !important;
    margin: 0 auto !important;
}

section[data-testid="stMain"] > div {
    background: rgba(0, 0, 40, 0.85) !important;
    border: 3px solid #00ffff;
    box-shadow: 0 0 20px #00ffff, 0 0 40px rgba(0,255,255,0.2);
    padding: 12px;
}

/* ══ TYPOGRAPHY ══ */
* { font-family: 'Arial', 'Helvetica', sans-serif !important; }

h1 {
    font-family: 'Arial Black', 'Arial Bold', sans-serif !important;
    text-transform: uppercase;
    letter-spacing: 4px;
    text-align: center;
    padding: 10px 4px;
    animation: rainbow-txt 2s linear infinite;
    text-shadow: 3px 3px 0 #000;
    border-bottom: 3px double #ff00ff;
    margin-bottom: 12px !important;
}
h2, h3 {
    font-family: 'Arial Black', 'Arial Bold', sans-serif !important;
    text-transform: uppercase;
    color: #00ffff !important;
    letter-spacing: 2px;
    text-shadow: 2px 2px 0 #000, 0 0 10px #00ffff;
}

@keyframes rainbow-txt {
    0%   { color: #ff0000; }
    16%  { color: #ff8800; }
    33%  { color: #ffff00; }
    50%  { color: #00ff00; }
    66%  { color: #00ffff; }
    83%  { color: #ff00ff; }
    100% { color: #ff0000; }
}

@keyframes neon-pulse {
    0%,100% { box-shadow: 0 0 5px #ff00ff, 0 0 10px #ff00ff; }
    50%      { box-shadow: 0 0 20px #ff00ff, 0 0 40px #ff00ff, 0 0 60px #ff00ff; }
}

@keyframes blink {
    0%,100% { opacity: 1; }
    50%      { opacity: 0; }
}

/* ══ BUTTONS — niezaznaczone: ciemne + biały tekst ══ */
div[data-testid="stButton"] > button {
    background: #0a0a2e !important;
    color: #ffffff !important;
    border-radius: 0 !important;
    border: 2px solid #3333aa !important;
    font-family: 'Arial', 'Helvetica', sans-serif !important;
    font-weight: bold !important;
    font-size: 12px !important;
    text-transform: uppercase !important;
    letter-spacing: 0.5px !important;
    min-height: 44px !important;
    padding: 4px 6px !important;
    transition: none !important;
    line-height: 1.3 !important;
}
div[data-testid="stButton"] > button:hover {
    background: #111155 !important;
    border-color: #6666ff !important;
    color: #00ffff !important;
}

/* Primary = neon zaznaczone */
div[data-testid="stButton"] > button[kind="primary"] {
    background: #cc00cc !important;
    color: #ffffff !important;
    border: 2px solid #ffff00 !important;
    text-shadow: 1px 1px 2px #000 !important;
    animation: neon-pulse 1.5s ease-in-out infinite !important;
    font-size: 11px !important;
}

/* ══ TEXT INPUTS ══ */
div[data-testid="stTextInput"] input {
    background: #000 !important;
    color: #00ff00 !important;
    border: 2px solid #00ff00 !important;
    border-radius: 0 !important;
    font-family: 'Courier New', monospace !important;
    font-size: 14px !important;
    caret-color: #00ff00;
}
div[data-testid="stTextInput"] input:focus {
    box-shadow: 0 0 8px #00ff00 !important;
}
div[data-testid="stTextInput"] label {
    color: #00ffff !important;
    font-weight: bold !important;
}

/* ══ SELECTBOX ══ */
div[data-testid="stSelectbox"] > div > div {
    background: #c0c0c0 !important;
    border-radius: 0 !important;
    color: #000 !important;
    border: 2px inset !important;
}
div[data-testid="stSelectbox"] label {
    color: #ffff00 !important;
    font-weight: bold !important;
}

/* ══ MARKDOWN TEXT ══ */
div[data-testid="stMarkdownContainer"] p { color: #ccccff !important; }

/* ══ ALERTS ══ */
div[data-testid="stAlert"][data-baseweb="notification"] {
    border-radius: 0 !important;
    background: #001100 !important;
    border-left: 6px solid #00ff00 !important;
    color: #00ff00 !important;
}

/* ══ DIVIDER ══ */
hr {
    border: none !important;
    border-top: 3px double #ff00ff !important;
    margin: 12px 0 !important;
}

/* ══ CAPTION ══ */
div[data-testid="stCaptionContainer"] p { color: #8888ff !important; font-style: italic !important; }

/* ══ METRIC ══ */
div[data-testid="stMetric"] {
    background: #000030 !important;
    border: 2px solid #0088ff !important;
    padding: 6px !important;
}
div[data-testid="stMetric"] label { color: #00ffff !important; }
[data-testid="stMetricValue"] { color: #ffff00 !important; font-family: 'Courier New', monospace !important; }

/* ══ CUSTOM CLASSES ══ */
.chip {
    display: inline-block;
    padding: 3px 10px;
    font-size: 12px;
    font-weight: bold;
    margin: 2px;
    border-radius: 0;
    font-family: 'Arial', sans-serif !important;
    letter-spacing: 1px;
}
.chip-me   { background: #ff00ff; color: #000; border: 2px solid #ffff00; text-shadow: none; }
.chip-opp  { background: #00ff00; color: #000; border: 2px solid #ffff00; }
.chip-grey { background: #444; color: #aaa; border: 2px solid #666; }

.bingo-banner {
    text-align: center;
    font-size: 48px;
    padding: 16px;
    font-family: 'Impact', sans-serif !important;
    background: repeating-linear-gradient(
        45deg,
        #ff0000, #ff0000 10px,
        #ffff00 10px, #ffff00 20px,
        #00ff00 20px, #00ff00 30px,
        #00ffff 30px, #00ffff 40px,
        #ff00ff 40px, #ff00ff 50px
    );
    background-size: 200% 200%;
    animation: stripe-move 1s linear infinite;
    color: #fff;
    text-shadow: 3px 3px 0 #000, -1px -1px 0 #000;
    border: 5px solid #000;
    letter-spacing: 6px;
}
@keyframes stripe-move {
    0%   { background-position: 0 0; }
    100% { background-position: 100px 0; }
}

.share-box {
    background: #000;
    border: 3px solid #00ffff;
    padding: 14px;
    margin: 8px 0;
    word-break: break-all;
    font-family: 'Courier New', monospace !important;
    font-size: 13px;
    color: #00ffff;
    box-shadow: 0 0 15px #00ffff;
}

.retro-header {
    background: linear-gradient(180deg, #000080 0%, #0000c8 50%, #000080 100%);
    color: #ffffff;
    padding: 4px 10px;
    font-family: 'Arial', sans-serif !important;
    font-size: 12px;
    font-weight: bold;
    display: flex;
    justify-content: space-between;
    border-bottom: 2px solid #000;
    margin-bottom: 8px;
}
</style>
""", unsafe_allow_html=True)

# ─── Supabase ─────────────────────────────────────────────────────────────────
@st.cache_resource
def get_sb():
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

sb = get_sb()

# ─── DB helpers ───────────────────────────────────────────────────────────────
def db_create_game(name, items, grid_size, free_center):
    r = sb.table("bingo_games").insert({
        "name": name,
        "items": items,
        "grid_size": grid_size,
        "free_center": free_center,
    }).execute()
    return r.data[0]

def db_get_game(game_id):
    r = sb.table("bingo_games").select("*").eq("id", game_id).execute()
    return r.data[0] if r.data else None

def db_create_player(game_id, name, grid_order):
    r = sb.table("bingo_players").insert({
        "game_id": game_id,
        "name": name,
        "grid_order": grid_order,
    }).execute()
    return r.data[0]

def db_get_player(player_id):
    if not player_id:
        return None
    r = sb.table("bingo_players").select("*").eq("id", player_id).execute()
    return r.data[0] if r.data else None

def db_get_players(game_id):
    r = sb.table("bingo_players").select("id, name").eq("game_id", game_id).execute()
    return r.data

def db_get_marks(player_id):
    r = sb.table("bingo_marks").select("item_index").eq("player_id", player_id).execute()
    return {m["item_index"] for m in r.data}

def db_toggle_mark(game_id, player_id, item_index):
    existing = (
        sb.table("bingo_marks")
        .select("id")
        .eq("player_id", player_id)
        .eq("item_index", item_index)
        .execute()
    )
    if existing.data:
        sb.table("bingo_marks").delete().eq("id", existing.data[0]["id"]).execute()
        return False
    sb.table("bingo_marks").insert({
        "game_id": game_id,
        "player_id": player_id,
        "item_index": item_index,
    }).execute()
    return True

def db_get_mark_count(player_id):
    r = sb.table("bingo_marks").select("id", count="exact").eq("player_id", player_id).execute()
    return r.count or 0

def db_reset_game(game):
    """Czyści zaznaczenia wszystkich graczy i losuje im nowe plansze."""
    sb.table("bingo_marks").delete().eq("game_id", game["id"]).execute()
    for p in db_get_players(game["id"]):
        grid_order = make_grid_order(
            len(game["items"]), game["grid_size"], game["free_center"]
        )
        sb.table("bingo_players").update({"grid_order": grid_order}).eq("id", p["id"]).execute()

# ─── Game logic ───────────────────────────────────────────────────────────────
def make_grid_order(num_items, grid_size, free_center):
    total = grid_size * grid_size
    slots = total - (1 if free_center else 0)
    indices = list(range(num_items))
    random.shuffle(indices)
    indices = indices[:slots]
    if free_center:
        center = total // 2
        indices.insert(center, -1)   # -1 = FREE
    return indices

def check_bingo(grid_order, marks, grid_size):
    def hit(pos):
        idx = grid_order[pos]
        return idx == -1 or idx in marks

    n = grid_size
    for r in range(n):
        if all(hit(r * n + c) for c in range(n)):
            return True
    for c in range(n):
        if all(hit(r * n + c) for r in range(n)):
            return True
    if all(hit(i * n + i) for i in range(n)):
        return True
    if all(hit(i * n + (n - 1 - i)) for i in range(n)):
        return True
    return False

# ─── Bingo card renderer ──────────────────────────────────────────────────────
def render_card(game, player, marks, interactive=True):
    items      = game["items"]
    grid_order = player["grid_order"]
    n          = game["grid_size"]
    game_id    = game["id"]
    player_id  = player["id"]

    for row in range(n):
        cols = st.columns(n)
        for col in range(n):
            pos = row * n + col
            idx = grid_order[pos]
            is_free   = idx == -1
            is_marked = is_free or (idx in marks)

            if is_free:
                label = "⭐\nFREE"
            else:
                name = items[idx] if idx < len(items) else "?"
                label = (name[:22] + "…") if len(name) > 22 else name
                if is_marked:
                    label = "✅ " + label

            with cols[col]:
                if interactive and not is_free:
                    if st.button(
                        label,
                        key=f"c_{row}_{col}",
                        use_container_width=True,
                        type="primary" if is_marked else "secondary",
                    ):
                        db_toggle_mark(game_id, player_id, idx)
                        st.rerun()
                else:
                    st.button(
                        label,
                        key=f"c_{row}_{col}",
                        use_container_width=True,
                        type="primary" if is_marked else "secondary",
                        disabled=True,
                    )

# ─── Pages ────────────────────────────────────────────────────────────────────
def page_home():
    st.markdown('<marquee behavior="scroll" direction="left" style="color:#ffff00;font-family:Impact;font-size:18px;letter-spacing:3px;">★ BINGO ZONE 3000 ★ PLAY NOW ★ BINGO ZONE 3000 ★ PLAY NOW ★</marquee>', unsafe_allow_html=True)
    st.title("🎯 BINGO 🎯")
    st.markdown('<p style="color:#00ffff;text-align:center;font-weight:bold;font-size:15px;">» Stwórz własną planszę • Zagraj z przyjacielem • Każdy na swoim telefonie! «</p>', unsafe_allow_html=True)
    st.markdown('<hr style="border:2px solid #ffff00;">', unsafe_allow_html=True)

    if st.button("✏️ [ UTWÓRZ NOWĄ GRĘ ]", use_container_width=True, type="primary"):
        st.session_state.page = "create"
        st.rerun()

    st.markdown('<p style="color:#8888ff;text-align:center;font-size:12px;font-style:italic;">Masz już link do gry? Otwórz go na swoim telefonie.</p>', unsafe_allow_html=True)
    st.markdown('<p style="text-align:center;animation:blink 1s infinite;color:#ff00ff;font-weight:bold;">· · · · · · · · · · · · · · · · · · · ·</p>', unsafe_allow_html=True)


def page_create():
    st.markdown('<div class="retro-header"><span>■ KREATOR GRY BINGO v1.0</span><span>[ ? ][ □ ][ ✕ ]</span></div>', unsafe_allow_html=True)
    st.title("✏️ NOWA GRA")

    if st.button("◄ WRÓĆ"):
        st.session_state.page = "home"
        st.rerun()

    game_name = st.text_input(">> NAZWA GRY:", placeholder="np. Bingo na imprezie 🎉")

    grid_map = {
        "3×3  (9 haseł)": 3,
        "4×4  (16 haseł)": 4,
        "5×5  (24 hasła + FREE)": 5,
    }
    grid_label = st.selectbox(">> ROZMIAR PLANSZY:", list(grid_map.keys()), index=2)
    grid_size  = grid_map[grid_label]
    free_center = grid_size == 5
    num_items   = grid_size ** 2 - (1 if free_center else 0)

    st.markdown(f'<p style="color:#ffff00;font-family:Impact;font-size:16px;letter-spacing:2px;">▶ WPISZ {num_items} HASEŁ:</p>', unsafe_allow_html=True)

    # Pre-fill from session if returning to edit
    saved = st.session_state.get("draft_items", [""] * num_items)
    if len(saved) != num_items:
        saved = [""] * num_items

    items = []
    for i in range(0, num_items, 2):
        cols = st.columns(2)
        for j, c in enumerate(cols):
            idx = i + j
            if idx >= num_items:
                break
            with c:
                v = c.text_input(
                    f"{idx + 1}.",
                    value=saved[idx],
                    key=f"item_{idx}",
                    placeholder=f"Hasło {idx + 1}",
                )
                items.append(v.strip())

    st.session_state.draft_items = items
    st.divider()

    if st.button("🎮 [ UTWÓRZ GRĘ! ]", use_container_width=True, type="primary"):
        filled = [x for x in items if x]
        if not game_name.strip():
            st.error("⚠ BŁĄD: Podaj nazwę gry!")
        elif len(filled) < num_items:
            missing = num_items - len(filled)
            st.error(f"⚠ BŁĄD: Brakuje {missing} haseł — wypełnij wszystkie pola.")
        else:
            with st.spinner(">>> INICJALIZACJA GRY... PROSZĘ CZEKAĆ..."):
                game = db_create_game(game_name.strip(), items, grid_size, free_center)
            st.session_state.created_game_id = game["id"]
            st.session_state.pop("draft_items", None)
            st.session_state.page = "share"
            st.rerun()


def page_share():
    game_id = st.session_state.get("created_game_id")
    if not game_id:
        st.session_state.page = "home"
        st.rerun()
        return

    game = db_get_game(game_id)
    if not game:
        st.error("BŁĄD KRYTYCZNY — nie znaleziono gry.")
        return

    st.markdown('<marquee behavior="alternate" style="color:#00ff00;font-family:Impact;font-size:20px;">★★★ GRA GOTOWA! ★★★ GRA GOTOWA! ★★★</marquee>', unsafe_allow_html=True)
    st.title("🎉 GRA GOTOWA!")
    st.markdown(f'<p style="color:#00ff00;font-weight:bold;font-size:16px;border:2px solid #00ff00;padding:8px;">► {game["name"]} ◄ {game["grid_size"]}×{game["grid_size"]}</p>', unsafe_allow_html=True)

    base = st.secrets.get("APP_URL", "https://twoja-aplikacja.streamlit.app")
    link = f"{base}?game={game_id}"

    st.markdown('<p style="color:#ffff00;font-family:Impact;font-size:14px;letter-spacing:2px;">📲 WYŚLIJ TEN LINK ZNAJOMEMU:</p>', unsafe_allow_html=True)
    st.markdown(f'<div class="share-box">{link}</div>', unsafe_allow_html=True)
    st.markdown('<p style="color:#8888ff;font-size:12px;">► Każda osoba po wejściu w link dostaje swoją losową planszę ◄</p>', unsafe_allow_html=True)

    st.divider()
    if st.button("▶ [ ZACZNIJ GRAĆ! ]", use_container_width=True, type="primary"):
        st.query_params["game"] = game_id
        st.session_state.pop("created_game_id", None)
        st.session_state.pop("page", None)
        st.rerun()


def page_join(game):
    st.markdown('<div class="retro-header"><span>■ BINGO ZONE 3000</span><span>[ ? ][ □ ][ ✕ ]</span></div>', unsafe_allow_html=True)
    st.title(f"🎯 {game['name']}")
    n = game["grid_size"]
    fc = " + FREE" if game["free_center"] else ""
    st.markdown(f'<p style="color:#ffff00;font-family:\'Courier New\',monospace;font-size:13px;">PLANSZA: {n}×{n}{fc} &nbsp;|&nbsp; STATUS: <span style="color:#00ff00;animation:blink 1s infinite;">ONLINE</span></p>', unsafe_allow_html=True)

    players = db_get_players(game["id"])
    if players:
        names = ", ".join(p["name"] for p in players)
        st.markdown(f'<span class="chip chip-grey">👥 Już grają: {names}</span>', unsafe_allow_html=True)
        st.markdown("")

    st.divider()
    st.markdown('<p style="color:#00ffff;font-family:Impact;font-size:16px;letter-spacing:2px;">▶ WPISZ SWOJE IMIĘ GRACZA:</p>', unsafe_allow_html=True)
    name = st.text_input("", placeholder="GRACZ_1")

    if st.button("🎮 [ DOŁĄCZ DO GRY! ]", use_container_width=True, type="primary"):
        if not name.strip():
            st.error("⚠ BŁĄD: Wpisz imię, żeby dołączyć.")
        else:
            grid_order = make_grid_order(
                len(game["items"]), game["grid_size"], game["free_center"]
            )
            player = db_create_player(game["id"], name.strip(), grid_order)
            st.session_state.player_id = player["id"]
            # Zapisz player_id w URL — przeżyje odświeżenie i powrót do karty
            st.query_params["p"] = player["id"]
            st.rerun()


def render_reset(game):
    # Stan w session_state, żeby auto-odświeżanie nie zamykało potwierdzenia
    confirm_key = f"confirm_reset_{game['id']}"
    st.divider()

    if not st.session_state.get(confirm_key):
        if st.button("↺ [ RESETUJ GRĘ ]", key="reset_ask", use_container_width=True):
            st.session_state[confirm_key] = True
            st.rerun()
        return

    st.warning("Zresetować grę? Zaznaczenia WSZYSTKICH graczy znikną, a każdy dostanie nową losową planszę.")
    col_yes, col_no = st.columns(2)
    with col_yes:
        if st.button("✔ [ TAK, RESETUJ ]", key="reset_yes", use_container_width=True, type="primary"):
            db_reset_game(game)
            st.session_state.pop(confirm_key, None)
            st.rerun()
    with col_no:
        if st.button("✕ [ ANULUJ ]", key="reset_no", use_container_width=True):
            st.session_state.pop(confirm_key, None)
            st.rerun()


def page_play(game, player):
    marks    = db_get_marks(player["id"])
    has_bingo = check_bingo(player["grid_order"], marks, game["grid_size"])

    st.markdown('<div class="retro-header"><span>■ BINGO ZONE 3000</span><span>[ ? ][ □ ][ ✕ ]</span></div>', unsafe_allow_html=True)
    st.title(f"🎯 {game['name']}")

    all_players = db_get_players(game["id"])
    opponents   = [p for p in all_players if p["id"] != player["id"]]
    col_me, col_opp = st.columns(2)

    my_count    = len(marks) + (1 if game["free_center"] else 0)
    total_cells = game["grid_size"] ** 2
    with col_me:
        st.markdown(
            f'<span class="chip chip-me">P1: {player["name"]} [{my_count}/{total_cells}]</span>',
            unsafe_allow_html=True,
        )
    with col_opp:
        if opponents:
            opp       = opponents[0]
            opp_count = db_get_mark_count(opp["id"]) + (1 if game["free_center"] else 0)
            st.markdown(
                f'<span class="chip chip-opp">P2: {opp["name"]} [{opp_count}/{total_cells}]</span>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<span class="chip chip-grey">P2: &lt;CZEKA NA GRACZA...&gt;</span>',
                unsafe_allow_html=True,
            )

    if has_bingo:
        st.balloons()
        st.markdown('<div class="bingo-banner">★ BINGO! ★</div>', unsafe_allow_html=True)
        st.markdown('<marquee behavior="alternate" style="color:#ffff00;font-size:16px;font-family:Impact;">*** GRATULACJE! WYGRAŁEŚ! *** GRATULACJE! WYGRAŁEŚ! ***</marquee>', unsafe_allow_html=True)

    st.divider()
    render_card(game, player, marks)
    st.divider()

    col_r, col_i = st.columns([1, 1])
    with col_r:
        if st.button("⟳ [ ODŚWIEŻ ]", use_container_width=True):
            st.rerun()
    with col_i:
        marked_count = len(marks) + (1 if game["free_center"] else 0)
        st.markdown(f'<p style="color:#ffff00;font-family:\'Courier New\',monospace;font-size:13px;text-align:center;border:2px solid #333;padding:6px;">ZAZNACZONE:<br><span style="color:#00ff00;font-size:18px;">{marked_count}/{total_cells}</span></p>', unsafe_allow_html=True)
    st.markdown('<p style="color:#555;font-size:11px;text-align:center;font-style:italic;">Auto-sync co 5s • Kliknij pole aby zaznaczyć</p>', unsafe_allow_html=True)

    render_reset(game)

    # Auto-odświeżanie co 5 sekund (synchronizacja ze znajomym)
    st_autorefresh(interval=5000, key="game_autorefresh")


# ─── Router ───────────────────────────────────────────────────────────────────
game_id = st.query_params.get("game")

if game_id:
    game = db_get_game(game_id)
    if not game:
        st.error("❌ Nie znaleziono gry. Sprawdź link.")
        if st.button("🏠 Strona główna"):
            st.query_params.clear()
            st.rerun()
    else:
        # Szukaj player_id najpierw w URL (?p=...), potem w session_state
        pid = st.query_params.get("p") or st.session_state.get("player_id")
        player = db_get_player(pid)
        if player and player["game_id"] != game_id:
            player = None
        if player:
            # Utrzymuj player_id w session_state i URL
            st.session_state.player_id = player["id"]
            if not st.query_params.get("p"):
                st.query_params["p"] = player["id"]
            page_play(game, player)
        else:
            page_join(game)

elif st.session_state.get("page") == "create":
    page_create()
elif st.session_state.get("page") == "share":
    page_share()
else:
    page_home()
