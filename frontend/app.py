import html
import os
from typing import Any

import requests
import streamlit as st

# -------------------------------------------------------------------
# HabitMind — redesigned Streamlit frontend
# Keeps the existing FastAPI contract and SQLite-backed data model.
# -------------------------------------------------------------------

API_BASE = os.getenv("HABIT_API_URL", "http://127.0.0.1:8000").rstrip("/")
REQUEST_TIMEOUT = 12

st.set_page_config(
    page_title="HabitMind — твои привычки",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------- Styling ----------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
      --ink: #20243a;
      --muted: #81869b;
      --purple: #7667e8;
      --purple-dark: #6253d6;
      --lavender: #f0efff;
      --line: #ececf4;
      --canvas: #f7f8fc;
      --mint: #e7f7ef;
    }

    html, body, [class*="css"] {
      font-family: 'DM Sans', sans-serif;
    }
    .stApp { background: var(--canvas); color: var(--ink); }
    [data-testid="stHeader"] { background: rgba(247,248,252,.88); }
    [data-testid="stToolbar"] { right: 1rem; }
    .block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1440px; }
    [data-testid="stSidebar"] {
      background: #fff;
      border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.6rem; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--muted); }
    [data-testid="stRadio"] > div { gap: .35rem; }
    [data-testid="stRadio"] label {
      padding: .58rem .75rem;
      border-radius: 12px;
      color: #555b73;
      font-weight: 600;
    }
    [data-testid="stRadio"] label:has(input:checked) {
      background: var(--lavender);
      color: var(--purple-dark);
    }
    [data-testid="stRadio"] label p { font-size: .94rem; }
    h1, h2, h3 { font-family: 'Manrope', sans-serif !important; color: var(--ink); letter-spacing: -.035em; }
    h1 { font-size: 2.15rem !important; font-weight: 800 !important; }
    h2 { font-size: 1.35rem !important; font-weight: 800 !important; }
    h3 { font-size: 1.05rem !important; font-weight: 700 !important; }
    p, label, span { letter-spacing: -.01em; }
    .brand {
      display:flex; align-items:center; gap:10px; margin: 0 0 1.9rem 0;
      font-family:'Manrope',sans-serif; font-size:1.35rem; font-weight:800; color:var(--ink);
    }
    .brand-mark {
      width:36px; height:36px; border-radius:12px; display:grid; place-items:center;
      color:white; background:linear-gradient(135deg,#9488ff,#6556db); font-size:1.15rem;
      box-shadow:0 7px 18px rgba(118,103,232,.25);
    }
    .eyebrow { color:var(--purple); font-size:.75rem; font-weight:800; letter-spacing:.13em; text-transform:uppercase; }
    .page-subtitle { color:var(--muted); margin-top:-.6rem; font-size:.98rem; }
    .hero {
      background:linear-gradient(115deg,#292b50 0%,#4e4b8d 58%,#7667e8 100%);
      border-radius:24px; padding:28px 30px; color:white; position:relative; overflow:hidden;
      box-shadow:0 14px 36px rgba(62,58,127,.16); margin: 1.1rem 0 1.35rem 0;
    }
    .hero:after {
      content:""; position:absolute; width:230px; height:230px; border-radius:50%;
      border:1px solid rgba(255,255,255,.14); right:-45px; top:-105px;
      box-shadow:0 0 0 25px rgba(255,255,255,.035),0 0 0 55px rgba(255,255,255,.025);
    }
    .hero h2 { color:white !important; font-size:1.55rem !important; margin:.35rem 0 .45rem 0; }
    .hero p { color:rgba(255,255,255,.78); margin:0; max-width:610px; }
    .hero-tag { color:#d9d5ff; font-size:.75rem; font-weight:800; letter-spacing:.12em; text-transform:uppercase; }
    .stat-card {
      background:white; border:1px solid var(--line); border-radius:18px; padding:18px 19px;
      min-height:116px; box-shadow:0 3px 12px rgba(37,40,75,.025);
    }
    .stat-label { color:var(--muted); font-size:.82rem; font-weight:600; }
    .stat-value { color:var(--ink); font-family:'Manrope',sans-serif; font-size:1.85rem; font-weight:800; margin:.2rem 0; }
    .stat-note { color:#9297a9; font-size:.76rem; }
    .section-head { display:flex; justify-content:space-between; align-items:center; margin:1.5rem 0 .75rem 0; }
    .section-kicker { color:var(--muted); font-size:.82rem; }
    .habit-card {
      background:#fff; border:1px solid var(--line); border-radius:17px; padding:17px 18px;
      margin:.45rem 0 .7rem 0; box-shadow:0 3px 12px rgba(37,40,75,.025);
    }
    .habit-title { color:var(--ink); font-weight:800; font-size:1rem; margin-bottom:5px; }
    .habit-note { color:#85899b; font-size:.85rem; margin-bottom:8px; }
    .pill {
      display:inline-block; border-radius:30px; padding:4px 9px; font-size:.7rem; font-weight:800;
      background:#f1f0ff; color:#695bd2; margin-right:5px;
    }
    .pill-done { background:#e8f7ef; color:#27845a; }
    .pill-pending { background:#fff4e7; color:#b7782c; }
    .coach-card {
      background:linear-gradient(145deg,#f0efff,#faf9ff); border:1px solid #e4e1ff;
      border-radius:20px; padding:22px;
    }
    .coach-icon {
      display:grid; place-items:center; width:43px; height:43px; border-radius:14px;
      background:#fff; color:var(--purple); font-size:1.25rem; box-shadow:0 4px 14px rgba(91,80,190,.1);
    }
    .tip {
      background:white; border:1px solid #e8e6fb; border-radius:14px; padding:13px 15px;
      color:#565b75; font-size:.88rem; margin-top:10px;
    }
    div.stButton > button, div.stFormSubmitButton > button {
      border-radius:11px; border:1px solid #e4e3ef; font-weight:700; min-height:2.55rem;
      transition:all .15s ease;
    }
    div.stButton > button[kind="primary"], div.stFormSubmitButton > button[kind="primary"] {
      background:var(--purple); border-color:var(--purple); color:white;
    }
    div.stButton > button[kind="primary"]:hover, div.stFormSubmitButton > button[kind="primary"]:hover {
      background:var(--purple-dark); border-color:var(--purple-dark); color:white;
    }
    [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea, [data-testid="stSelectbox"] > div {
      border-radius:11px;
    }
    [data-testid="stProgressBar"] > div > div { background:linear-gradient(90deg,#9488ff,#6556db); }
    hr { border-color:var(--line); }
    .small-muted { color:var(--muted); font-size:.82rem; }
    .empty-state {
      background:white; border:1px dashed #dcdbea; border-radius:18px; padding:28px;
      text-align:center; color:#85899b;
    }
    .footer-note { color:#a0a4b3; font-size:.75rem; text-align:center; padding-top:2rem; }

    /* Цвет текста сообщений AI Coach */
    .stChatMessage [data-testid="stMarkdownContainer"],
    .stChatMessage [data-testid="stMarkdownContainer"] p,
    .stChatMessage [data-testid="stMarkdownContainer"] li,
    .stChatMessage [data-testid="stMarkdownContainer"] strong {
        color: #24243a !important;
    }
    /* Кнопки HabitMind */
    .stButton > button {
        background-color: #30345F !important;
        color: #FFFFFF !important;
        border: 1px solid #30345F !important;
        border-radius: 12px !important;
        transition: all 0.2s ease !important;
    }

    /* Текст внутри кнопок */
    .stButton > button p,
    .stButton > button span {
        color: #FFFFFF !important;
    }

    /* Наведение */
    .stButton > button:hover {
        background-color: #A9C9F5 !important;
        border-color: #A9C9F5 !important;
        color: #24345A !important;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(48, 52, 95, 0.15);
    }

    .stButton > button:hover p,
    .stButton > button:hover span {
        color: #24345A !important;
    }

    /* Нажатие */
    .stButton > button:active {
        background-color: #879FD4 !important;
    }
    /* Мягкие цвета аватаров в чате */
    [data-testid="stChatMessageAvatarUser"] {
        background-color: #E1EEE5 !important;
        color: #527A61 !important;
    }

    [data-testid="stChatMessageAvatarAssistant"] {
        background-color: #E9E1FA !important;
        color: #7156A5 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------ API helpers -------------------------

def api_request(method: str, path: str, **kwargs: Any) -> requests.Response:
    return requests.request(
        method,
        f"{API_BASE}{path}",
        timeout=REQUEST_TIMEOUT,
        **kwargs,
    )


def load_habits() -> tuple[list[dict[str, Any]], str | None]:
    try:
        response = api_request("GET", "/habits")
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, list):
            return [], "API вернул неожиданный формат данных."
        return data, None
    except requests.exceptions.ConnectionError:
        return [], f"Не удалось подключиться к API ({API_BASE}). Запусти FastAPI и обнови страницу."
    except requests.exceptions.Timeout:
        return [], "Сервер слишком долго отвечает. Попробуй обновить страницу."
    except requests.exceptions.RequestException as exc:
        return [], f"Ошибка при загрузке привычек: {exc}"


def safe(value: Any) -> str:
    return html.escape(str(value)) if value is not None else ""


def show_api_error(response: requests.Response, action: str) -> None:
    try:
        detail = response.json().get("detail", response.text)
    except Exception:
        detail = response.text
    st.error(f"{action}: {detail or 'неизвестная ошибка'}")


def habit_card(habit: dict[str, Any]) -> None:
    done = bool(habit.get("completed"))
    status_class = "pill-done" if done else "pill-pending"
    status_text = "Выполнено" if done else "В процессе"
    priority = habit.get("priority")
    frequency = habit.get("frequency")
    notes = habit.get("notes")

    tags = f'<span class="pill {status_class}">{status_text}</span>'
    if priority:
        tags += f'<span class="pill">{safe(priority)}</span>'
    if frequency:
        tags += f'<span class="pill">{safe(frequency)}</span>'

    st.markdown(
        f"""
        <div class="habit-card">
          <div class="habit-title">{safe(habit.get('name', 'Без названия'))}</div>
          {f'<div class="habit-note">{safe(notes)}</div>' if notes else ''}
          {tags}
        </div>
        """,
        unsafe_allow_html=True,
    )


# ------------------------------- Sidebar ----------------------------

with st.sidebar:
    st.markdown(
        '<div class="brand"><span class="brand-mark">✦</span> HabitMind</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="eyebrow">ТВОЁ ПРОСТРАНСТВО</div>', unsafe_allow_html=True)
    page = st.radio(
        "Навигация",
        ["✦  Обзор", "◷  Мои привычки", "✧  AI Coach"],
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**Маленькие шаги — большие перемены.**")
    st.markdown(
        '<p class="small-muted">Отслеживай прогресс, замечай свои победы и двигайся в собственном темпе.</p>',
        unsafe_allow_html=True,
    )
    st.divider()
    st.markdown(
        f'<p class="small-muted">API · {safe(API_BASE)}</p>',
        unsafe_allow_html=True,
    )

habits, load_error = load_habits()
total = len(habits)
completed = sum(1 for h in habits if h.get("completed"))
pending = total - completed
percent = round(completed / total * 100) if total else 0

# -------------------------------- Overview --------------------------

if page == "✦  Обзор":
    st.markdown('<div class="eyebrow">ТВОЙ ПРОГРЕСС НАЧИНАЕТСЯ ЗДЕСЬ</div>', unsafe_allow_html=True)
    st.title("Добро пожаловать 👋")
    st.markdown('<div class="page-subtitle">Каждый день — возможность стать немного ближе к себе.</div>', unsafe_allow_html=True)

    st.markdown(
        """
        <div class="hero">
          <div class="hero-tag">ТВОЙ ПУТЬ К ЛУЧШЕЙ ВЕРСИИ СЕБЯ</div>
          <h2>Не стремись к идеалу. Стремись к постоянству.</h2>
          <p>Создавай ритм, который подходит именно тебе. Даже маленькое действие — уже движение вперёд.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if load_error:
        st.warning(load_error)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            f'<div class="stat-card"><div class="stat-label">Всего привычек</div><div class="stat-value">{total}</div><div class="stat-note">Твой личный список целей</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="stat-card"><div class="stat-label">Выполнено</div><div class="stat-value">{completed}</div><div class="stat-note">Отмеченные как внедрённые</div></div>',
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f'<div class="stat-card"><div class="stat-label">Ещё в процессе</div><div class="stat-value">{pending}</div><div class="stat-note">Всё начинается с одного шага</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="section-head"><h2>Общий прогресс</h2><span class="section-kicker">Текущий статус привычек</span></div>', unsafe_allow_html=True)
    st.progress(percent / 100 if total else 0)
    left, right = st.columns([3, 1])
    with left:
        st.markdown(f"**{percent}%** привычек отмечено как внедрённые")
        st.caption("Этот показатель отражает текущий статус привычек, а не историю ежедневного выполнения.")
    with right:
        st.metric("Прогресс", f"{percent}%")

    st.markdown('<div class="section-head"><h2>Твои привычки</h2></div>', unsafe_allow_html=True)
    if not habits:
        st.markdown(
            '<div class="empty-state"><div style="font-size:2rem">✦</div><b>Здесь скоро появятся твои привычки</b><br/>Добавь первую цель — и начни свой путь.</div>',
            unsafe_allow_html=True,
        )
    else:
        for habit in habits[:5]:
            habit_card(habit)
        if total > 5:
            st.caption(f"И ещё {total - 5} привычек — открой раздел «Мои привычки».")

    
    st.markdown(
        '<div class="section-head"><h2>Быстрое добавление привычек</h2></div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="coach-card">
        <div style="display:flex; align-items:center; gap:12px; margin-bottom:12px;">
            <div class="coach-icon">✦</div>
            <h3 style="margin:0;">Твой помощник HabitMind</h3>
        </div>
        <div class="small-muted">
            Напиши, какую привычку хочешь добавить.
            Я помогу оформить её и сохранить в твой список.
        </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "overview_chat_history" not in st.session_state:
        st.session_state.overview_chat_history = []

    if not st.session_state.overview_chat_history:
        with st.chat_message("assistant"):
            st.markdown(
                "Привет! 👋 Напиши, какую привычку хочешь добавить.\n\n"
                "Например: «Добавь прогулку на 30 минут каждый день»."
            )

    for message in st.session_state.overview_chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input(
        "Например: добавь чтение перед сном",
        key="overview_habit_input",
    )

    if prompt:
        st.session_state.overview_chat_history.append({
            "role": "user",
            "content": prompt,
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Помогаю добавить привычку..."):
                try:
                    response = requests.post(
                        f"{API_BASE}/ai/add-habit",
                        json={"message": prompt},
                        timeout=120,
                    )
                    response.raise_for_status()

                    data = response.json()
                    answer = data["answer"]

                    st.markdown(answer)

                    st.session_state.overview_chat_history.append({
                        "role": "assistant",
                        "content": answer,
                    })

                    if data.get("created_habit"):
                        st.rerun()

                except requests.exceptions.RequestException as exc:
                    st.error(f"Не удалось связаться с AI: {exc}")
                except (ValueError, KeyError):
                    st.error("Сервер вернул неожиданный ответ.")

# ----------------------------- Habit manager ------------------------

elif page == "◷  Мои привычки":
    st.markdown('<div class="eyebrow">ТВОЯ СИСТЕМА ПРИВЫЧЕК</div>', unsafe_allow_html=True)
    st.title("Мои привычки")
    st.markdown('<div class="page-subtitle">Добавляй полезные действия, отмечай результаты и настраивай свой ритм.</div>', unsafe_allow_html=True)

    if load_error:
        st.warning(load_error)

    with st.expander("＋  Добавить новую привычку", expanded=not habits):
        with st.form("create_habit_form", clear_on_submit=True):
            new_name = st.text_input("Название *", placeholder="Например, читать 15 минут")
            new_notes = st.text_area("Описание", placeholder="Зачем тебе эта привычка? Как будешь её выполнять?", height=80)
            a, b = st.columns(2)
            with a:
                new_priority = st.selectbox("Приоритет", ["Не выбран", "Очень важно", "Важно", "Средне", "Опционально"])
            with b:
                new_frequency = st.selectbox("Частота", ["Каждый день", "По будням", "3 раза в неделю", "Раз в неделю", "По своему графику"])
            submitted = st.form_submit_button("Создать привычку", type="primary", use_container_width=True)
            if submitted:
                if not new_name.strip():
                    st.warning("Укажи название привычки.")
                else:
                    payload = {
                        "name": new_name.strip(),
                        "notes": new_notes.strip() or None,
                        "priority": None if new_priority == "Не выбран" else new_priority,
                        "frequency": new_frequency,
                    }
                    try:
                        response = api_request("POST", "/habits", json=payload)
                        if response.ok:
                            st.success("Привычка добавлена!")
                            st.rerun()
                        else:
                            show_api_error(response, "Не удалось создать привычку")
                    except requests.exceptions.RequestException as exc:
                        st.error(f"Не удалось связаться с API: {exc}")

    st.markdown('<div class="section-head"><h2>Твой список</h2></div>', unsafe_allow_html=True)
    filter_value = st.selectbox("Показать", ["Все привычки", "В процессе", "Внедрённые"], label_visibility="collapsed")
    filtered = habits
    if filter_value == "В процессе":
        filtered = [h for h in habits if not h.get("completed")]
    elif filter_value == "Внедрённые":
        filtered = [h for h in habits if h.get("completed")]

    if not filtered:
        st.markdown('<div class="empty-state">В этой категории пока нет привычек.</div>', unsafe_allow_html=True)

    for habit in filtered:
        habit_id = habit["id"]
        with st.container(border=True):
            title_col, status_col = st.columns([4, 1])
            with title_col:
                st.markdown(f"### {safe(habit.get('name', 'Без названия'))}")
                if habit.get("notes"):
                    st.caption(habit["notes"])
                details = []
                if habit.get("frequency"):
                    details.append(f"◷ {habit['frequency']}")
                if habit.get("priority"):
                    details.append(f"✦ {habit['priority']}")
                if details:
                    st.caption("  ·  ".join(details))
            with status_col:
                st.markdown(
                    f'<span class="pill {"pill-done" if habit.get("completed") else "pill-pending"}">{ "Внедрено" if habit.get("completed") else "В процессе" }</span>',
                    unsafe_allow_html=True,
                )

            action_cols = st.columns([1, 1, 1, 2])
            with action_cols[0]:
                button_label = "Вернуть" if habit.get("completed") else "Выполнено"
                if st.button(button_label, key=f"toggle_{habit_id}", type="primary", use_container_width=True):
                    try:
                        response = api_request("PUT", f"/habits/{habit_id}", json={"completed": not habit.get("completed", False)})
                        if response.ok:
                            st.rerun()
                        else:
                            show_api_error(response, "Не удалось обновить статус")
                    except requests.exceptions.RequestException as exc:
                        st.error(f"Ошибка соединения: {exc}")
            with action_cols[1]:
                edit_key = f"edit_open_{habit_id}"
                if st.button("Изменить", key=f"edit_btn_{habit_id}", use_container_width=True):
                    st.session_state[edit_key] = not st.session_state.get(edit_key, False)
            with action_cols[2]:
                delete_key = f"confirm_delete_{habit_id}"
                if st.button("Удалить", key=f"delete_btn_{habit_id}", use_container_width=True):
                    st.session_state[delete_key] = not st.session_state.get(delete_key, False)

            if st.session_state.get(f"edit_open_{habit_id}", False):
                with st.form(f"edit_form_{habit_id}"):
                    edit_name = st.text_input("Название", value=habit.get("name") or "")
                    edit_notes = st.text_area("Описание", value=habit.get("notes") or "", height=70)
                    p_options = ["Не выбран", "Очень важно", "Важно", "Средне", "Опционально"]
                    current_priority = habit.get("priority") or "Не выбран"
                    edit_priority = st.selectbox("Приоритет", p_options, index=p_options.index(current_priority) if current_priority in p_options else 0)
                    edit_frequency = st.text_input("Частота", value=habit.get("frequency") or "")
                    save = st.form_submit_button("Сохранить изменения", type="primary")
                    if save:
                        if not edit_name.strip():
                            st.warning("Название не может быть пустым.")
                        else:
                            payload = {
                                "name": edit_name.strip(),
                                "notes": edit_notes.strip() or None,
                                "priority": None if edit_priority == "Не выбран" else edit_priority,
                                "frequency": edit_frequency.strip() or None,
                            }
                            try:
                                response = api_request("PUT", f"/habits/{habit_id}", json=payload)
                                if response.ok:
                                    st.session_state[f"edit_open_{habit_id}"] = False
                                    st.success("Изменения сохранены.")
                                    st.rerun()
                                else:
                                    show_api_error(response, "Не удалось сохранить изменения")
                            except requests.exceptions.RequestException as exc:
                                st.error(f"Ошибка соединения: {exc}")

            if st.session_state.get(delete_key, False):
                st.warning("Удалить эту привычку? Это действие нельзя отменить.")
                yes_col, no_col = st.columns(2)
                with yes_col:
                    if st.button("Да, удалить", key=f"delete_yes_{habit_id}", type="primary", use_container_width=True):
                        try:
                            response = api_request("DELETE", f"/habits/{habit_id}")
                            if response.ok:
                                st.success("Привычка удалена.")
                                st.rerun()
                            else:
                                show_api_error(response, "Не удалось удалить привычку")
                        except requests.exceptions.RequestException as exc:
                            st.error(f"Ошибка соединения: {exc}")
                with no_col:
                    if st.button("Отмена", key=f"delete_no_{habit_id}", use_container_width=True):
                        st.session_state[delete_key] = False
                        st.rerun()


# -------------------------------- AI Coach --------------------------

else:
    st.markdown(
        '<div class="eyebrow">ТВОЙ ПЕРСОНАЛЬНЫЙ ПОМОЩНИК</div>',
        unsafe_allow_html=True
    )
    st.title("AI Habit Coach ✧")
    st.markdown(
        '<div class="page-subtitle">Твой персональный наставник на базе Qwen. '
        'Поддержка без давления и чувства вины.</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="hero">
          <div class="hero-tag">HABITMIND INTELLIGENCE</div>
          <h2>Привычки должны работать на тебя.</h2>
          <p>Обсуждай свои цели, анализируй привычки и получай
          реалистичные рекомендации от AI Coach.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # История диалога
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Заголовок чата и очистка
    chat_col, clear_col = st.columns([4, 1])

    with chat_col:
        st.markdown("### ✧ Твой AI-наставник")

    with clear_col:
        if st.button("Очистить чат", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

    st.markdown(
        '<div class="small-muted">Можешь спросить о своих привычках, '
        'мотивации, планировании или попросить составить план.</div>',
        unsafe_allow_html=True
    )

    # Приветственное сообщение
    if not st.session_state.chat_history:
        with st.chat_message("assistant"):
            st.markdown(
                "Привет! 👋 Я твой HabitMind AI Coach.\n\n"
                "Я уже могу анализировать твои привычки и помогать "
                "делать небольшие шаги к целям.\n\n"
                "С чего начнём? ✨"
            )

    # Показываем историю
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Поле ввода
    prompt = st.chat_input("Напиши сообщение AI Coach...")

    if prompt:
        # Формируем контекст предыдущего диалога
        previous_messages = st.session_state.chat_history[-10:]

        conversation = "\n".join(
            [
                f"{'Пользователь' if m['role'] == 'user' else 'AI Coach'}: "
                f"{m['content']}"
                for m in previous_messages
            ]
        )

        full_message = (
            f"История нашего диалога:\n{conversation}\n\n"
            f"Новое сообщение пользователя:\n{prompt}\n\n"
            "Продолжай разговор с учётом предыдущего контекста. "
            "Не повторяй приветствие без необходимости."
        )

        # Сохраняем и показываем сообщение пользователя
        st.session_state.chat_history.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        # Отправляем запрос в FastAPI
        with st.chat_message("assistant"):
            with st.spinner("HabitMind AI анализирует твои привычки..."):
                try:
                    response = requests.post(
                        f"{API_BASE}/ai/chat",
                        json={"message": full_message},
                        timeout=120
                    )

                    response.raise_for_status()
                    answer = response.json()["answer"]

                    st.markdown(answer)

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer
                    })

                except requests.exceptions.Timeout:
                    st.error(
                        "AI Coach отвечает слишком долго. "
                        "Попробуй отправить сообщение ещё раз."
                    )

                except requests.exceptions.RequestException as exc:
                    st.error(f"Ошибка подключения к AI Coach: {exc}")

                except (ValueError, KeyError):
                    st.error(
                        "Сервер вернул неожиданный ответ. "
                        "Проверь работу FastAPI."
                    )

    # Контекст привычек
    with st.expander("Мои привычки — контекст для AI Coach"):
        if load_error:
            st.warning(load_error)
        elif not habits:
            st.info("Пока привычек нет. Добавь их в разделе «Мои привычки».")
        else:
            st.caption(
                f"Всего: {total} · Выполнено: {completed} · "
                f"В процессе: {pending}"
            )

            for h in habits:
                status = "✓" if h.get("completed") else "○"
                st.markdown(
                    f"- {status} **{safe(h.get('name'))}**"
                    + (
                        f" · {safe(h.get('frequency'))}"
                        if h.get("frequency") else ""
                    )
                )