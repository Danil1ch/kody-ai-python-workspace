/** Russian UI strings (default locale). */



const STRINGS_RU = {

  user_meta: "Учится в Kody",

  track_label: "Трек",

  track_current: "Сейчас",

  track_name: "Разобраться в коде вместе с нейросетями",

  path_label: "Путь обучения",

  streak: "—",

  streak_title: "Серия занятий — скоро",

  streak_hint: "Продолжай по урокам, чтобы открыть серию.",

  settings_title: "Настройки",

  lesson_load_error: "Не удалось загрузить урок из JSON или файл ещё не добавлен.",

  lesson_loading: "Загрузка урока…",

  predict_wrong_generic: "Пока не так. Проверь вопрос и вывод ещё раз.",
  predict_wrong_case: "Почти: проверь заглавные и строчные буквы. В выводе Python регистр важен.",
  predict_wrong_punct:
    "Почти: проверь пробелы и знаки препинания. Нужно написать ровно как в выводе.",

  block_unsupported: (t) =>
    `Этот тип блока («${String(t)}») пока не поддерживается в веб‑интерфейсе.`,

  sidebar_lesson_unavailable: "Материал ещё готовится",



  phase_foundation: "Основы",

  phase_flow: "Поток и ветки",

  phase_structure: "Структуры данных",

  phase_debug: "Отладка и разбор ошибок",

  phase_portfolio: "Проект и портфолио",



  lesson_vars: "Переменные и print",

  lesson_types: "Типы данных",

  lesson_input: "Ввод данных",

  lesson_if: "if / else",

  lesson_for: "Цикл for",

  lesson_while: "Цикл while",

  lesson_bool: "Логика и условия",

  lesson_break: "break и continue",

  lesson_lists: "Списки",

  lesson_dicts: "Словари",

  lesson_fns: "Функции",

  lesson_scope: "Область видимости",

  lesson_traceback: "Читаем текст ошибки",

  lesson_trace_ai: "Разбор кода ИИ",

  lesson_fix_ai: "Исправляем код ИИ",

  lesson_cli: "Консольная утилита",

  lesson_ship: "Публикация в GitHub",



  eyebrow: "Основы · урок 1",

  title: "Переменные и print",

  goal_label: "Цель:",

  goal_text:

    "научиться читать простую программу, представлять память компьютера и предсказывать вывод до запуска",



  kody_intro:

    "Ниже — короткая программа на Python. Переменные сохраняют значения; функция ",

  kody_intro_2:

    " выводит текст и числа в консоль. Пройди по шагам кнопкой «Дальше», загляни в блок «Память», затем ответь на вопрос — и только после этого меняй код справа.",

  kody_intro_next: "Дальше",



  trace_title: "Пошаговый разбор",

  trace_steps: (completed, total) =>

    completed >= total ? `Шагов пройдено: ${total} из ${total}` : `Пройдено шагов: ${completed} из ${total}`,

  trace_memory: "Память",

  trace_no_vars: "пока нет переменных",

  trace_output: "Вывод",

  trace_output_placeholder: "Вывод появится по мере выполнения",

  trace_done: "\n✓ код выполнен",

  trace_btn_reset: "Сброс",

  trace_btn_back: "Назад",

  trace_btn_next: "Дальше",

  trace_msg_idle: "Нажми «Дальше», чтобы выполнить первую строку",

  trace_msg_assign: (n) => `Сохранено значение переменной ${n}`,

  trace_msg_print: "Строка отправлена в вывод",

  trace_msg_done: "Все строки выполнены — можно переходить к вопросу ниже.",



  predict_title: "Предскажи вывод",

  predict_correct: "Готово",

  predict_locked_hint: "Сначала заверши пошаговый разбор выше — так проще попасть в ответ.",

  predict_q_pre: "Что выведет выражение ",

  predict_q_post: ", если память уже такая, как в разборе?",

  predict_placeholder: "Число или текст без кавычек",
  predict_accuracy_hint: "Пиши ровно как в выводе: регистр, пробелы и знаки важны.",

  predict_btn_check: "Проверить",

  predict_btn_hint: "Подсказка",

  predict_wrong: [
    "Почти. В блоке «Память» посмотри на ",
    " — какое там значение? Сопоставь его с вопросом.",
  ],

  predict_feedback_ok: "Верно: сравни значение в памяти с тем, что спрашивает выражение.",

  predict_hint_detail:
    "Подсказка: посмотри в блоке «Память», какие значения уже записаны, и что делает выражение.",



  modify_title: "Задание в редакторе",

  modify_locked_hint: "Сначала ответь верно на вопрос в блоке «Предскажи вывод».",

  modify_lock_chip: "Ответ в блоке выше",

  modify_status_waiting: "Ждём запуск",

  modify_status_success: "Задание выполнено",

  modify_btn_hint: "Подсказка",

  modify_btn_hint_title:
    "Подсказка от Kody по заданию в редакторе (или текст из урока, если AI недоступен)",

  modify_desc:
    "Измени код в панели справа по условию урока: смотри текст задания и ожидаемый вывод.",

  modify_tip: "Подсказка: меняй только то, что указано в задании, и проверяй вывод после запуска.",

  modify_almost:

    "Почти: проверь задание — часто важна именно нужная строка вывода (вторая или последняя непустая), без лишнего текста.",



  completion_locked: "Финальный шаг",

  completion_locked_sub:

    "Заверши пошаговый разбор, верный ответ в блоке «Предскажи вывод» и задание в редакторе справа.",

  completion_unlocked: "Урок пройден",

  completion_unlocked_sub:
    "Отличная работа. Нажми «К следующей теме», чтобы открыть следующий урок по дорожке (если он уже есть).",

  completion_continue: "К следующей теме",

  completion_no_next: "Следующий урок ещё не добавлен.",

  mentor_btn_wrong_ask: "Спросить Kody",

  mentor_kind_hint: "Подсказка",

  mentor_kind_wrong_predict: "Разбор ответа",

  mentor_kind_explain_error: "Ошибка запуска",

  mentor_kind_check_explanation: "Проверка понимания",

  mentor_kind_lesson_question: "Вопрос",

  kody_dock_subtitle: "Наставник по текущему уроку",

  kody_side_header: "Kody — твой помощник",

  kody_side_empty: "Спроси по уроку или нажми подсказку.",

  kody_dock_disabled: "Урок не загружен — панель Kody недоступна.",

  kody_dock_placeholder: "Спроси Kody по этому уроку…",
  kody_dock_placeholder_followup: "Ответь на уточнение Kody…",
  kody_dock_followup_hint: "Сейчас Kody ждёт уточнение по твоему объяснению.",

  kody_dock_send: "Отправить",

  kody_dock_ctrl_enter: "Ctrl+Enter — отправить",

  kody_dock_enter_hint: "Enter — отправить · Shift+Enter — новая строка",

  kody_dock_what_next: "Что дальше?",

  kody_dock_what_next_prompt: "Что мне делать дальше в этом уроке?",

  kody_dock_completion_hint_prompt:
    "Что мне улучшить в объяснении или в коде, чтобы завершить урок?",

  kody_dock_general_hint_prompt: "Дай короткую подсказку, на что обратить внимание на текущем шаге урока.",

  kody_dock_role_user: "Ты",

  kody_dock_role_system: "Действие",

  lab_error_dock_hint: "Разбор ошибки — в панели Kody ниже (кнопка «Объяснить ошибку»).",

  mentor_quick_system_hint: "Подсказка по текущему шагу урока",

  predict_btn_hint_title_ai: "Подсказка от Kody (или текст урока, если AI недоступен)",

  predict_btn_hint_title_static: "Текстовая подсказка из урока",

  explanation_status_passed: "Понимание принято.",

  explanation_status_partial: "Почти — уточни формулировку и проверь снова.",

  explanation_status_failed: "Пока недостаточно — попробуй объяснить ещё раз.",

  explanation_status_skipped: "Самопроверка без AI — можно идти дальше.",

  explanation_followup_in_chat: "Ответь на уточнение Kody в чате справа.",

  explanation_skip_ai: "Продолжить без AI-проверки",

  mentor_btn_explain_error: "Объяснить ошибку",

  mentor_btn_check_explain: "Проверить объяснение",

  mentor_explain_prompt: "Объясни своими словами, что произошло в этом уроке",

  mentor_explain_placeholder: "Например: что делали переменные и print…",

  mentor_panel_empty:
    "Подсказки наставника появятся здесь, когда нажмёшь кнопки у вопроса, после ошибки запуска или проверки объяснения.",

  mentor_panel_thinking: "Kody думает…",

  mentor_line_hint: (n) => `Подсказка: посмотри строку ${n} в редакторе.`,

  lab_stdin_label: "Ввод программы (stdin)",

  lab_stdin_placeholder: "Текст для input() — по одной строке на вызов, если их несколько",

  lab_python: "Python 3",

  lab_btn_run: "Запуск",

  lab_btn_reset: "Сброс кода",

  lab_btn_reset_title: "Вернуть код урока",

  lab_status_ready: "Запуск не выполнялся",

  lab_status_match: "Совпадает с эталоном",

  lab_status_err: "Ошибка при запуске",

  lab_status_ran: "Запуск завершён",

  lab_status_task_ok: "Задание урока выполнено",

  lab_status_task_almost: "В выводе есть 20, но не на второй строке",

  lab_status_bridge: "Не удалось выполнить код",

  lab_run_kbd: "Ctrl+Enter",

  lab_task_locked_trace: "Сначала заверши пошаговый разбор в центре.",

  lab_task_locked_predict: "Сначала ответь верно в блоке «Предскажи вывод».",

  lab_run_locked_predict: "Сначала предскажи вывод в блоке урока — кнопка «Запуск» откроется после верного ответа.",

  lab_task_body: "Выполни условие из текста задания и проверь вывод.",

  lab_card_expected: "Сравнение с эталоном",

  lab_card_expected_meta: "необязательно",

  lab_expected_summary: "По желанию: введите ожидаемый текст и проверим совпадение.",

  lab_card_output: "Вывод программы",

  lab_card_task: "Сейчас в редакторе",

  lab_compact_task_title: "Текущая задача",

  lab_compact_status_trace: "Сначала пошаговый разбор в уроке",

  lab_compact_status_predict: "Сначала ответь в «Предскажи вывод»",

  lab_compact_status_done: "Выполнено",

  lab_compact_status_run: "Ждём запуска",

  lab_compact_status_change: "Нужно изменить код",

  lab_compact_status_almost: "Почти — доработай вывод",

  lab_compact_status_err: "Ошибка запуска",

  lab_output_empty: "Запусти код кнопкой «Запуск» или ⌘Enter / Ctrl+Enter.",

  lab_no_output: "(пусто)",

  lab_match_ok: "Совпадает",

  lab_match_no: "Пока не совпадает",

  lab_expected_placeholder: "Вставь текст для сравнения…",

  lab_task_hint: "Сверяй вывод с тем, что требует урок.",

  flow_show_trace: "Показать пример",

  flow_show_hint: "Показать подсказку",

  flow_summary_theory: "Теория",

  flow_summary_trace: "Пошаговый пример",

  flow_summary_predict: "Предсказание",

  flow_trace_done_short: (n) => `Все шаги выполнены (${n})`,

  flow_trace_progress: (step, total) => `Шаги: ${step} из ${total}`,

  flow_locked_trace: "Откроется после кнопки «Показать пример»",

  flow_locked_predict: "Откроется после разбора примера",

  flow_locked_modify: "Откроется после правильного предсказания",

  flow_locked_completion: "Откроется после практики в редакторе",

  flow_lesson_completed: "Урок пройден",

  lab_status_theory_read: "Сначала прочитай теорию слева",

  lab_status_trace_readonly: "Сначала пройди пошаговый пример слева",

  lab_status_predict_first: "Сначала предскажи вывод в уроке",

  lab_status_explain_phase: "Теперь объясни своими словами, что делает код",

  lab_readonly_title: "Редактор заблокирован на этом шаге",

  lab_follow_lesson_left: "Следуй шагам в колонке слева.",

  // ===== Workspace (web shell) =====
  ws_student_default: "Студент",
  ws_unavailable: "Недоступно.",
  ws_ai_unavailable: "Kody недоступен. Добавь API ключ в настройках.",
  ws_chat_empty:
    "Пиши код, запускай и спрашивай, если что-то непонятно. Kody увидит текущий код, вывод и ошибку.",
  ws_chat_thinking: "Kody думает…",
  ws_chat_placeholder: "Спроси Kody что угодно по коду...",
  ws_editor_placeholder: '# Напиши Python-код здесь\nprint(\"Привет, Kody\")',
  ws_tabs_label: "Файлы",
  ws_new_tab: "Новая вкладка",
  ws_max_tabs: "Максимум 5 вкладок",
  ws_undo_title: "Откатить последнюю правку Kody",
  ws_undo_label: "↶ Undo",
  ws_run_btn: "▶ Запустить",
  ws_output_empty: "Запусти код, чтобы увидеть вывод.",
  ws_output_no_output: "Программа ничего не вывела.",
  ws_system_added_learning_map: "Добавлено в карту обучения.",
  ws_system_applied_code: "Применена правка кода.",
  ws_system_applied_both: "Применено: правка кода и карта обучения.",
  ws_system_undone: "Откатил последнюю правку.",
  ws_system_declined: "Отклонено — карту обучения не менял.",
  ws_actions_title_notes: "Kody предлагает обновить карту обучения",
  ws_actions_title_code: "Kody предлагает правку кода",
  ws_actions_title_both: "Kody предлагает правку кода и обновление карты",
  ws_action_add: "Добавить",
  ws_action_move: "Переместить",
  ws_action_update: "Обновить",
  ws_action_edit: "Правка",
  ws_action_insert: "Вставка",
  ws_action_code: "Код",
  ws_after_line: "после строки",
  ws_insert_at_top: "вставить в начало",
  ws_hint_prompt: "Дай короткую подсказку, что делать дальше.",
  delete: "Удалить",
  saved: "Сохранено",
  save_failed: "Не удалось сохранить",
  learning_map_title: "Карта обучения",
  learning_map_meta: "Понял / изучаю / не понял / вопросы",
  learning_map_add_placeholder: "Добавить заметку…",
  learning_map_add_btn: "Добавить",
  learning_map_section_picker: "Выбор секции",
  learning_map_questions_empty: "Добавь сюда вопросы, которые хочешь обсудить с Kody.",
  select_placeholder: "Выбери…",
  save: "Сохранить",
  close: "Закрыть",
  cancel: "Отмена",
  show: "Показать",
  hide: "Скрыть",

  profile_subtitle: "Учится в Kody",
  profile_badge_local: "локальный профиль",
  profile_badge_offline: "без моста",
  profile_section_main: "Основное",
  profile_name_label: "Имя",
  profile_name_placeholder: "Как тебя называть?",
  profile_section_streak: "Серия занятий",
  profile_streak_label: "дней подряд",
  profile_streak_hint: "Приходи каждый день",

  settings_subtitle: "Kody · Web рабочая область",
  settings_section_ai: "Подключение к модели",
  settings_provider: "Провайдер",
  settings_provider_help:
    "Если указан непустой API ключ, после сохранения провайдер будет выровнен по префиксу ключа.",
  settings_model: "Модель",
  settings_ollama_keyless: "Ollama работает локально, API ключ не нужен.",
  settings_api_key_label: "API ключ",
  settings_api_key_saved: "сохранён",
  settings_api_key_help:
    "Оставь поле пустым, чтобы не менять уже сохранённый ключ. Полный ключ никогда не показывается — только маска.",
  settings_key_status: "Статус ключа",
  settings_key_added: "ключ добавлен",
  settings_key_missing: "не сохранён",
  settings_save_ai: "Сохранить AI подключение",
  settings_delete_key: "Удалить ключ...",
  settings_delete_key_confirm: "Удалить ключ из локальной базы? Его нельзя будет восстановить.",
  settings_delete_key_apply: "Удалить ключ",
  settings_bridge_offline:
    "Мост Qt недоступен — общие настройки можно сохранить локально, API ключ и провайдер — только в приложении с мостом.",
  settings_section_language: "Язык",
  settings_language_title: "Язык интерфейса и ответов Kody",
  settings_language_subtitle: "Kody по умолчанию отвечает на языке интерфейса.",
  settings_section_about: "О приложении",
  settings_about_version: "Версия",
  settings_save_interface: "Сохранить интерфейс",
  output_title: "Вывод",
  ws_section_understood: "Понял",
  ws_section_studying: "Изучаю",
  ws_section_confused: "Не понял",
  ws_section_questions: "Вопросы",
  ws_apply: "Применить",
  ws_decline: "Отклонить",
};



// EN pack (workspace shell).
const STRINGS_EN = {
  lab_btn_run: "Run",
  streak_hint: "Keep practicing to build a streak.",
  lab_status_bridge: "Bridge unavailable.",
  kody_dock_what_next_prompt: "What should I do next?",

  // ===== Workspace (web shell) =====
  ws_student_default: "Student",
  ws_unavailable: "Unavailable.",
  ws_ai_unavailable: "Kody is unavailable. Add an API key in Settings.",
  ws_chat_empty:
    "Write code, run it, and ask if something is unclear. Kody sees your current code, output, and errors.",
  ws_chat_thinking: "Kody is thinking…",
  ws_chat_placeholder: "Ask Kody anything about your code...",
  ws_editor_placeholder: '# Write Python code here\nprint(\"Hi, Kody\")',
  ws_tabs_label: "Files",
  ws_new_tab: "New tab",
  ws_max_tabs: "Max 5 tabs",
  ws_undo_title: "Undo last Kody change",
  ws_undo_label: "↶ Undo",
  ws_run_btn: "▶ Run",
  ws_output_empty: "Run your code to see output.",
  ws_output_no_output: "The program produced no output.",
  ws_system_added_learning_map: "Added to the learning map.",
  ws_system_applied_code: "Applied code change.",
  ws_system_applied_both: "Applied: code change and learning map.",
  ws_system_undone: "Undid the last change.",
  ws_system_declined: "Declined — the learning map was not changed.",
  ws_actions_title_notes: "Kody suggests updating the learning map",
  ws_actions_title_code: "Kody suggests a code fix",
  ws_actions_title_both: "Kody suggests a code fix and a learning map update",
  ws_action_add: "Add",
  ws_action_move: "Move",
  ws_action_update: "Update",
  ws_action_edit: "Edit",
  ws_action_insert: "Insert",
  ws_action_code: "Code",
  ws_after_line: "after line",
  ws_insert_at_top: "insert at top",
  ws_hint_prompt: "Give me a short hint on what to do next.",
  delete: "Delete",
  saved: "Saved",
  save_failed: "Failed to save",
  learning_map_title: "Learning map",
  learning_map_meta: "Understood / studying / confused / questions",
  learning_map_add_placeholder: "Add a note…",
  learning_map_add_btn: "Add",
  learning_map_section_picker: "Select section",
  learning_map_questions_empty: "Add questions here that you want to discuss with Kody.",
  select_placeholder: "Select…",
  save: "Save",
  close: "Close",
  cancel: "Cancel",
  show: "Show",
  hide: "Hide",

  profile_subtitle: "Learning with Kody",
  profile_badge_local: "local profile",
  profile_badge_offline: "offline",
  profile_section_main: "Main",
  profile_name_label: "Name",
  profile_name_placeholder: "What should I call you?",
  profile_section_streak: "Streak",
  profile_streak_label: "days in a row",
  profile_streak_hint: "Come back every day",

  settings_subtitle: "Kody · Web workspace",
  settings_section_ai: "Model connection",
  settings_provider: "Provider",
  settings_provider_help:
    "If you provide a non-empty API key, the provider will be inferred from the key prefix after saving.",
  settings_model: "Model",
  settings_ollama_keyless: "Ollama runs locally — no API key required.",
  settings_api_key_label: "API key",
  settings_api_key_saved: "saved",
  settings_api_key_help:
    "Leave this field empty to keep the currently saved key. The full key is never shown — only a mask.",
  settings_key_status: "Key status",
  settings_key_added: "key added",
  settings_key_missing: "not saved",
  settings_save_ai: "Save AI connection",
  settings_delete_key: "Delete key...",
  settings_delete_key_confirm: "Delete the key from the local database? This cannot be undone.",
  settings_delete_key_apply: "Delete key",
  settings_bridge_offline:
    "Qt bridge is offline — you can save interface settings locally, but API key/provider require the bridge.",
  settings_section_language: "Language",
  settings_language_title: "UI & Kody response language",
  settings_language_subtitle: "By default, Kody replies in the UI language.",
  settings_section_about: "About",
  settings_about_version: "Version",
  settings_save_interface: "Save interface",
  output_title: "Output",
  ws_section_understood: "Understood",
  ws_section_studying: "Studying",
  ws_section_confused: "Confused",
  ws_section_questions: "Questions",
  ws_apply: "Apply",
  ws_decline: "Decline",
};

let LOCALE_ID = "ru";

export function setLocale(next) {
  const v = String(next || "").toLowerCase();
  LOCALE_ID = v === "en" ? "en" : "ru";
}

export function getLocale() {
  return LOCALE_ID;
}

export function T(key, ...args) {
  const dict = LOCALE_ID === "en" ? STRINGS_EN : STRINGS_RU;
  const v = dict[key] ?? (LOCALE_ID === "en" ? undefined : STRINGS_RU[key]);
  if (typeof v === "function") return v(...args);
  return v ?? String(key);
}

