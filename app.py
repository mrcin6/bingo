import streamlit as st
from supabase import create_client
import uuid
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
.block-container { padding: 1rem !important; max-width: 520px !important; margin: 0 auto; }

div[data-testid="stButton"] > button {
    border-radius: 12px;
    font-weight: 600;
    font-size: 15px;
    min-height: 48px;
}

.chip {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 600;
    margin: 2px;
}
.chip-me   { background: #667eea; color: white; }
.chip-opp  { background: #48bb78; color: white; }
.chip-grey { background: #e2e8f0; color: #4a5568; }

.bingo-banner {
    text-align: center;
    font-size: 52px;
    padding: 12px;
    background: linear-gradient(135deg, #667eea, #764ba2);
    border-radius: 16px;
    color: white;
    margin: 8px 0;
}

.share-box {
    background: #f7fafc;
    border: 2px dashed #667eea;
    border-radius: 12px;
    padding: 16px;
    margin: 8px 0;
    word-break: break-all;
    font-family: monospace;
    font-size: 14px;
    color: #2d3748;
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
    st.title("🎯 Bingo")
    st.markdown("Stwórz planszę bingo z własnymi hasłami i zagraj z przyjacielem — każdy na swoim telefonie!")
    st.divider()

    if st.button("✏️ Utwórz nową grę", use_container_width=True, type="primary"):
        st.session_state.page = "create"
        st.rerun()

    st.caption("Masz już link do gry? Otwórz go na swoim telefonie.")


def page_create():
    st.title("✏️ Nowa gra")

    if st.button("← Wróć"):
        st.session_state.page = "home"
        st.rerun()

    game_name = st.text_input("Nazwa gry", placeholder="np. Bingo na imprezie 🎉")

    grid_map = {
        "3×3  (9 haseł)": 3,
        "4×4  (16 haseł)": 4,
        "5×5  (24 hasła + FREE)": 5,
    }
    grid_label = st.selectbox("Rozmiar planszy", list(grid_map.keys()), index=2)
    grid_size  = grid_map[grid_label]
    free_center = grid_size == 5
    num_items   = grid_size ** 2 - (1 if free_center else 0)

    st.markdown(f"#### Wpisz {num_items} haseł:")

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

    if st.button("🎮 Utwórz grę!", use_container_width=True, type="primary"):
        filled = [x for x in items if x]
        if not game_name.strip():
            st.error("Podaj nazwę gry!")
        elif len(filled) < num_items:
            missing = num_items - len(filled)
            st.error(f"Brakuje {missing} haseł — wypełnij wszystkie pola.")
        else:
            with st.spinner("Tworzę grę…"):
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
        st.error("Błąd — nie znaleziono gry.")
        return

    st.title("🎉 Gra gotowa!")
    st.success(f"**{game['name']}** · {game['grid_size']}×{game['grid_size']}")

    base = st.secrets.get("APP_URL", "https://twoja-aplikacja.streamlit.app")
    link = f"{base}?game={game_id}"

    st.markdown("#### 📲 Wyślij ten link znajomemu:")
    st.markdown(f'<div class="share-box">{link}</div>', unsafe_allow_html=True)
    st.caption("Każda osoba po wejściu w link dostaje swoją losową planszę.")

    st.divider()
    if st.button("▶️ Zacznij grać!", use_container_width=True, type="primary"):
        st.query_params["game"] = game_id
        st.session_state.pop("created_game_id", None)
        st.session_state.pop("page", None)
        st.rerun()


def page_join(game):
    st.title(f"🎯 {game['name']}")
    n = game["grid_size"]
    fc = " + FREE" if game["free_center"] else ""
    st.caption(f"Plansza {n}×{n}{fc}")

    players = db_get_players(game["id"])
    if players:
        names = ", ".join(p["name"] for p in players)
        st.markdown(f'<span class="chip chip-grey">👥 Już grają: {names}</span>', unsafe_allow_html=True)
        st.markdown("")

    st.divider()
    st.markdown("### Podaj swoje imię:")
    name = st.text_input("Imię", placeholder="np. Marcin")

    if st.button("🎮 Dołącz!", use_container_width=True, type="primary"):
        if not name.strip():
            st.error("Wpisz imię, żeby dołączyć.")
        else:
            grid_order = make_grid_order(
                len(game["items"]), game["grid_size"], game["free_center"]
            )
            player = db_create_player(game["id"], name.strip(), grid_order)
            st.session_state.player_id = player["id"]
            st.rerun()


def page_play(game, player):
    marks    = db_get_marks(player["id"])
    has_bingo = check_bingo(player["grid_order"], marks, game["grid_size"])

    # Header
    st.markdown(f"## 🎯 {game['name']}")

    # Player chips
    all_players = db_get_players(game["id"])
    opponents   = [p for p in all_players if p["id"] != player["id"]]
    col_me, col_opp = st.columns(2)

    my_count    = len(marks) + (1 if game["free_center"] else 0)
    total_cells = game["grid_size"] ** 2
    with col_me:
        st.markdown(
            f'<span class="chip chip-me">👤 {player["name"]} · {my_count}/{total_cells} ✅</span>',
            unsafe_allow_html=True,
        )
    with col_opp:
        if opponents:
            opp       = opponents[0]
            opp_count = db_get_mark_count(opp["id"]) + (1 if game["free_center"] else 0)
            st.markdown(
                f'<span class="chip chip-opp">👥 {opp["name"]} · {opp_count}/{total_cells} ✅</span>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<span class="chip chip-grey">👥 Czeka na gracza…</span>',
                unsafe_allow_html=True,
            )

    if has_bingo:
        st.balloons()
        st.markdown('<div class="bingo-banner">🏆 BINGO! 🏆</div>', unsafe_allow_html=True)

    st.divider()
    render_card(game, player, marks)
    st.divider()

    col_r, col_i = st.columns([1, 1])
    with col_r:
        if st.button("🔄 Odśwież", use_container_width=True):
            st.rerun()
    with col_i:
        st.caption("Kliknij pole, żeby zaznaczyć. Odśwież, żeby zobaczyć postęp znajomego.")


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
        pid    = st.session_state.get("player_id")
        player = db_get_player(pid)
        if player and player["game_id"] != game_id:
            player = None
        if player:
            page_play(game, player)
        else:
            page_join(game)

elif st.session_state.get("page") == "create":
    page_create()
elif st.session_state.get("page") == "share":
    page_share()
else:
    page_home()
