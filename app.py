import random
import re

import streamlit as st

from tasks_data import TASKS

# ---------- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ (данные задач — tasks_data.py) ----------


def expr_to_latex(expr: str) -> str:
    """Строка задачи (ASCII) -> LaTeX: степени, дроби 1/(...) -> \\frac, * -> \\cdot."""
    s = expr.strip()
    s = re.sub(r"\^(\d+)", r"^{\1}", s)
    s = re.sub(r"1/\(([^)]+)\)", r"\\frac{1}{\1}", s)
    s = s.replace("*", r"\cdot")
    return s


def to_latex(task):
    # \displaystyle — полноразмерные дроби в блоке формулы
    return r"\displaystyle " + expr_to_latex(task["expr"])


def filter_tasks(group, level=None):
    data = [t for t in TASKS if t["group"] == group]
    if level is not None:
        data = [t for t in data if t["level"] == level]
    return sorted(data, key=lambda t: t["id"])


def get_progress(current_idx, total_tasks):
    if total_tasks == 0:
        return 0, "0/0"
    progress = (current_idx + 1) / total_tasks
    return progress, f"{current_idx + 1}/{total_tasks}"


def get_random_task(tasks_list):
    return random.choice(tasks_list) if tasks_list else None


def sync_mode_state(key_for_state):
    if st.session_state.last_mode_key != key_for_state:
        st.session_state.last_mode_key = key_for_state
        st.session_state.idx = 0
        st.session_state.correct_count = 0
        st.session_state.total_attempts = 0
        st.session_state.show_hint = False
        st.session_state.show_solution = False


def clamp_idx(idx, n):
    if n <= 0:
        return 0
    return max(0, min(idx, n - 1))


NAV_COLS = 5

LEVEL_DESCRIPTIONS = {
    "базовый": "Простые задачи на применение формулы разности квадратов",
    "средний": "Задачи с дополнительными линейными членами",
    "повышенный": "Задачи с коэффициентами и вынесением множителей",
    "углубленный": "Комплексные задачи с несколькими операциями",
}


def render_practice_page(
    *,
    page_subtitle: str,
    group: str,
    levels: list,
    key_prefix: str,
    is_homework: bool,
    metric_tasks_label: str,
):
    st.subheader(page_subtitle)
    level = st.selectbox(
        "Выбери уровень сложности:",
        levels,
        key=f"{key_prefix}_level_select",
    )
    current_tasks = filter_tasks(group, level)
    key_for_state = f"{group}_{level}"
    sync_mode_state(key_for_state)

    if not current_tasks:
        st.warning("В этом режиме пока нет задач.")
        return

    st.session_state.idx = clamp_idx(st.session_state.idx, len(current_tasks))
    task = current_tasks[st.session_state.idx]

    progress, progress_text = get_progress(st.session_state.idx, len(current_tasks))
    st.progress(progress, text=f"Прогресс: {progress_text}")

    if is_homework:
        st.markdown(f"**Задача {task['id']}** (уровень: {task['level']})")
    else:
        st.markdown(f"**Задача {task['id']}**")

    st.latex(to_latex(task))
    st.markdown(f"Где ${task['var']} = {task['value']}$.")

    user_answer = st.number_input(
        "Введи ответ:",
        step=1.0,
        format="%.0f",
        key=f"{key_prefix}_answer_{task['id']}",
    )

    tid = task["id"]
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        if st.button("⬅ Назад", use_container_width=True, key=f"{key_prefix}_back_{tid}"):
            st.session_state.idx -= 1
            st.session_state.show_hint = False
            st.session_state.show_solution = False

    with col2:
        if st.button("Проверить", type="primary", use_container_width=True, key=f"{key_prefix}_check_{tid}"):
            st.session_state.total_attempts += 1
            if user_answer == task["answer"]:
                st.session_state.correct_count += 1
                st.session_state.completed_tasks.add(task["id"])
                st.success("Верно! 👍")
            else:
                st.error(f"Неверно. Правильный ответ: {task['answer']}")

    with col3:
        if st.button("Вперёд ➡", use_container_width=True, key=f"{key_prefix}_next_{tid}"):
            st.session_state.idx += 1
            st.session_state.show_hint = False
            st.session_state.show_solution = False

    with col4:
        if st.button("Подсказка 💡", use_container_width=True, key=f"{key_prefix}_hint_{tid}"):
            st.session_state.show_hint = not st.session_state.show_hint
            st.session_state.show_solution = False

    with col5:
        if st.button("Случайная 🎲", use_container_width=True, key=f"{key_prefix}_random_{tid}"):
            picked = get_random_task(current_tasks)
            if picked is not None:
                st.session_state.idx = current_tasks.index(picked)
            st.session_state.show_hint = False
            st.session_state.show_solution = False

    sol_label = "Скрыть ответ" if st.session_state.show_solution else "Показать ответ 🔑"
    if st.button(sol_label, key=f"{key_prefix}_toggle_sol_{tid}"):
        st.session_state.show_solution = not st.session_state.show_solution
        st.session_state.show_hint = False

    if st.session_state.show_hint:
        st.info(f"**Подсказка:** {task['hint']}")

    if st.session_state.show_solution:
        st.success(f"**Правильный ответ:** {task['answer']}")

    st.markdown("---")
    col_stat1, col_stat2, col_stat3 = st.columns(3)
    with col_stat1:
        st.metric(metric_tasks_label, len(current_tasks))
    with col_stat2:
        st.metric(
            "Правильных ответов",
            f"{st.session_state.correct_count}/{st.session_state.total_attempts}",
        )
    with col_stat3:
        completion_rate = (
            st.session_state.correct_count / max(st.session_state.total_attempts, 1) * 100
        )
        st.metric("Успешность", f"{completion_rate:.1f}%")

    if is_homework:
        st.markdown("### Уровни сложности")
        st.info(f"**{level}**: {LEVEL_DESCRIPTIONS.get(level, '')}")

    st.markdown("### Быстрая навигация")
    n = len(current_tasks)
    for row_start in range(0, n, NAV_COLS):
        row_indices = list(range(row_start, min(row_start + NAV_COLS, n)))
        cols = st.columns(NAV_COLS)
        for j, i in enumerate(row_indices):
            with cols[j]:
                task_num = i + 1
                t = current_tasks[i]
                task_id = t["id"]
                if is_homework:
                    is_completed = task_id in st.session_state.completed_tasks
                    button_label = f"Задача {task_num}" + (" ✓" if is_completed else "")
                    btn_type = "primary" if is_completed else "secondary"
                    if st.button(
                        button_label,
                        key=f"{key_prefix}_nav_{task_id}_{row_start}_{j}",
                        use_container_width=True,
                        type=btn_type,
                    ):
                        st.session_state.idx = i
                        st.session_state.show_hint = False
                        st.session_state.show_solution = False
                else:
                    if st.button(
                        f"Задача {task_num}",
                        key=f"{key_prefix}_nav_{task_num}_{row_start}_{j}",
                        use_container_width=True,
                    ):
                        st.session_state.idx = i
                        st.session_state.show_hint = False
                        st.session_state.show_solution = False

# ---------- НАСТРОЙКА СОСТОЯНИЯ ----------

if "idx" not in st.session_state:
    st.session_state.idx = 0
if "correct_count" not in st.session_state:
    st.session_state.correct_count = 0
if "total_attempts" not in st.session_state:
    st.session_state.total_attempts = 0
if "show_hint" not in st.session_state:
    st.session_state.show_hint = False
if "last_mode_key" not in st.session_state:
    st.session_state.last_mode_key = ""
if "completed_tasks" not in st.session_state:
    st.session_state.completed_tasks = set()
if "show_solution" not in st.session_state:
    st.session_state.show_solution = False

# ---------- НАВИГАЦИЯ ПО СТРАНИЦАМ ----------

st.set_page_config(page_title="Тренажёр: разность квадратов и дроби", page_icon="🧮")

page = st.sidebar.radio(
    "Навигация",
    ["Теория", "Урок", "Домашнее задание"]
)

st.title("🧮 Тренажёр по алгебре: разность квадратов и дроби")

# ---------- СТРАНИЦА 1: ТЕОРИЯ ----------

if page == "Теория":
    st.header("Теория: разность квадратов + дроби")

    st.subheader("1. Формула разности квадратов")
    st.latex("a^{2} - b^{2} = (a - b)(a + b)")
    st.markdown(
        "В наших задачах вместо $a$ и $b$ стоят выражения типа $3b$ и $7$, $4x$ и $5$, $5y$ и $6$ и т.д. "
        "Например: $9b^{2} - 49 = (3b)^{2} - 7^{2} = (3b - 7)(3b + 7)$."
    )

    st.subheader("2. Как устроены дроби в задачах")
    st.markdown(
        "Всегда один и тот же шаблон:\n\n"
        "1. В скобках стоит разность двух дробей: $\\frac{1}{A} - \\frac{1}{B}$.\n\n"
        "2. Общий знаменатель: $A \\cdot B$.\n\n"
        "3. Числитель: $(B - A)$, поэтому в числителе дроби после приведения получается число."
    )
    st.latex(r"\frac{1}{A} - \frac{1}{B} = \frac{B - A}{A \cdot B}")

    st.subheader("3. Общая схема решения наших задач")
    st.markdown(
        "1. Разложи многочлен перед скобкой по формуле разности квадратов.\n"
        "2. Приведи дроби в скобках к общему знаменателю.\n"
        "3. Сократи общий множитель (его даёт разность квадратов).\n"
        "4. Упростив выражение до простого вида (например, `b + 1`), **только потом** подставь число.\n"
    )

    st.subheader("4. Пример по шагам")
    st.markdown("**Пример:**")
    st.latex("(9b^{2} - 49)\\left(\\frac{1}{3b - 7} - \\frac{1}{3b + 7}\\right) + b - 13")

    st.markdown(
        "1. Разложим разность квадратов: $9b^{2} - 49 = (3b - 7)(3b + 7)$.\n\n"
        "2. Приведём дроби к общему знаменателю:\n"
    )
    st.latex(
        r"""\frac{1}{3b - 7} - \frac{1}{3b + 7}
= \frac{(3b + 7) - (3b - 7)}{(3b - 7)(3b + 7)}
= \frac{14}{(3b - 7)(3b + 7)}"""
    )
    st.markdown(
        "3. Умножаем: $(3b - 7)(3b + 7) \\cdot \\frac{14}{(3b - 7)(3b + 7)} = 14$.\n\n"
        "4. Получаем простое выражение:\n"
    )
    st.latex("14 + b - 13 = b + 1")
    st.markdown(
        "5. Подстановка числа (например, $b = 345$) делается **в самом конце**: "
        "$345 + 1 = 346$."
    )

    st.info(
        "Главная идея: сначала **алгебра**, потом **арифметика**. "
        "Так считать намного легче и меньше шансов ошибиться."
    )

# ---------- СТРАНИЦА 2: УРОК ----------

elif page == "Урок":
    render_practice_page(
        page_subtitle="Работа на уроке",
        group="lesson",
        levels=["урок"],
        key_prefix="lesson",
        is_homework=False,
        metric_tasks_label="Задач в режиме",
    )

# ---------- СТРАНИЦА 3: ДОМАШНЕЕ ЗАДАНИЕ ----------

elif page == "Домашнее задание":
    render_practice_page(
        page_subtitle="Домашнее задание",
        group="homework",
        levels=["базовый", "средний", "повышенный", "углубленный"],
        key_prefix="hw",
        is_homework=True,
        metric_tasks_label="Задач в уровне",
    )