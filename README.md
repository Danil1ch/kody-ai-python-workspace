# Kody

<p align="center">
  <b>Локальная AI-среда для изучения Python через код, запуск, ошибки, чат и карту понимания.</b><br>
  <sub>Local AI-powered Python learning workspace: code, run, debug, ask, remember.</sub>
</p>

<p align="center">
  <img alt="Status" src="https://img.shields.io/badge/status-alpha-blue">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="PyQt6" src="https://img.shields.io/badge/PyQt6-Desktop-41CD52">
  <img alt="React" src="https://img.shields.io/badge/React%2018-Workspace-61DAFB?logo=react&logoColor=111">
  <img alt="Vite" src="https://img.shields.io/badge/Vite%206-Web%20UI-646CFF?logo=vite&logoColor=white">
</p>

> **Kody** — это не очередной линейный курс Python. Это рабочее место для самостоятельного обучения: пишешь код, запускаешь его локально, видишь вывод или ошибку, спрашиваешь AI-наставника и сохраняешь, что понял / изучаешь / не понял.

---

## Быстрая навигация

### Русский
- [Что такое Kody](#что-такое-kody)
- [Для кого](#для-кого)
- [Возможности](#возможности)
- [Как это работает](#как-это-работает)
- [Скриншоты](#скриншоты)
- [Технологии](#технологии)
- [Установка и запуск](#установка-и-запуск)
- [Настройка AI-провайдера](#настройка-ai-провайдера)
- [Структура проекта](#структура-проекта)
- [Безопасность и ограничения](#безопасность-и-ограничения)
- [Roadmap](#roadmap)
- [Статус проекта](#статус-проекта)

### English
- [What is Kody?](#what-is-kody)
- [Features](#features)
- [Tech stack](#tech-stack)
- [Install and run](#install-and-run)
- [AI setup](#ai-setup)

---

## Что такое Kody

**Kody** — desktop-приложение для изучения Python с AI-помощником внутри.

Главная идея простая:

```text
пишешь Python-код → запускаешь локально → видишь stdout/stderr → спрашиваешь Kody → фиксируешь понимание
```

Kody помогает учиться через практику, а не через скучные абстрактные уроки. Ты можешь проходить любой внешний курс, читать книгу, смотреть YouTube или просто экспериментировать с кодом — Kody становится твоей локальной Python-песочницей с AI-наставником.

Проект особенно полезен, если ты:

- учишь Python с нуля;
- хочешь понимать код, а не просто копировать ответы нейросети;
- используешь ChatGPT / Claude / DeepSeek / Gemini / Cursor для программирования и хочешь разбирать AI-generated code;
- часто видишь ошибки Python и не понимаешь, что они значат;
- хочешь вести личную карту: **что понял, что изучаешь, что не понял и какие вопросы остались**.

---

## Для кого

Kody сделан для людей, которые хотят изучать Python в живом формате:

- **Новички** — чтобы писать первые программы и сразу понимать вывод.
- **Vibe-coder’ы** — чтобы разбирать код, созданный AI, и постепенно начинать владеть им.
- **Студенты** — чтобы тренироваться, запускать куски кода и быстро разбирать ошибки.
- **Самоучки** — чтобы иметь одно место для кода, экспериментов, заметок и вопросов.
- **Те, кто не любит классический формат “прочитай параграф → реши тест”** — Kody ближе к рабочей среде, чем к школьному курсу.

---

## Возможности

### Python Workspace

- редактор `main.py`;
- локальный запуск Python-кода;
- вывод `stdout` и ошибки `stderr` в отдельной панели;
- подсветка строк, связанных с traceback;
- сохранение состояния workspace.

### AI-наставник Kody

- чат прямо внутри приложения;
- Kody видит текущий код, вывод, ошибку и контекст обучения;
- может объяснить код;
- может объяснить ошибку;
- может проверить твоё понимание;
- может предложить маленькое практическое задание;
- отвечает на русском или английском в зависимости от языка интерфейса / сообщения пользователя.

### Карта обучения

Слева находится личная Learning Map:

- **Понял** — что уже стало понятно;
- **Изучаю** — темы в процессе;
- **Не понял** — что пока вызывает трудности;
- **Вопросы** — что хочется спросить или разобрать позже.

Kody может предлагать изменения в карту обучения через безопасные **suggested actions**:

```text
AI предлагает → приложение валидирует → пользователь нажимает “Применить” → карта обновляется
```

Без подтверждения пользователя Kody не меняет заметки.

### Профиль и настройки

- локальный профиль пользователя;
- серия занятий / streak;
- выбор AI-провайдера;
- выбор модели;
- хранение API-ключа локально;
- переключение языка интерфейса RU / EN.

---

## Как это работает

Kody состоит из desktop-оболочки и встроенного веб-интерфейса:

```text
Python / PyQt6 / Qt WebEngine
        ↓
QWebChannel bridge
        ↓
React + Vite workspace UI
        ↓
CodeRunner + AIClient + local storage
```

### Поток запуска кода

```text
React editor → bridge.runCode(code, stdin) → Python CodeRunner → stdout/stderr → UI
```

### Поток общения с AI

```text
Пользователь пишет вопрос
        ↓
Frontend отправляет currentCode + stdout + stderr + learningMap + userMessage
        ↓
Python backend вызывает выбранного AI-провайдера
        ↓
Ответ возвращается в чат
        ↓
Если есть suggestedActions — UI показывает “Применить / Отклонить”
```

### Агентность без хаоса

Kody не “кликает по UI” и не меняет всё сам. Он может предложить действия:

- добавить тему в “Понял”;
- добавить вопрос;
- переместить тему;
- обновить формулировку заметки.

Но приложение применяет это только после подтверждения пользователя.

---

## Скриншоты

> Добавь реальные скриншоты проекта в папку `docs/screenshots/` и раскомментируй изображения ниже.

<!--
<p align="center">
  <img src="docs/screenshots/workspace.png" alt="Kody Workspace" width="900">
</p>

<p align="center">
  <img src="docs/screenshots/settings.png" alt="Kody Settings" width="700">
</p>
-->

---

## Технологии

### Desktop / Backend

- **Python 3.10+**
- **PyQt6**
- **PyQt6-WebEngine**
- **QWebChannel**
- **SQLite**
- **requests**

### Frontend

- **React 18**
- **Vite 6**
- CSS без тяжёлого UI-фреймворка
- локальный state + bridge storage

### AI-провайдеры

Архитектура рассчитана на OpenAI-like и несколько популярных провайдеров через `app/ai/providers.py`, например:

- OpenRouter;
- OpenAI-compatible endpoints;
- Anthropic;
- Google;
- Ollama;
- Groq;
- Cohere;
- xAI;
- другие совместимые API.

Доступность конкретных моделей зависит от твоего ключа и провайдера.

---

## Установка и запуск

### 1. Клонировать репозиторий

```bash
git clone https://github.com/Danil1ch/kody-ai-python-workspace.git
cd kody-ai-python-workspace
```

### 2. Создать виртуальное окружение

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Установить Python-зависимости

```bash
pip install -r requirements.txt
```

### 4. Собрать веб-интерфейс

```bash
cd app/web
npm install
npm run build
cd ../..
```

### 5. Запустить Kody

```bash
python main.py
```

---

## Настройка AI-провайдера

При первом запуске Kody покажет онбординг и экран подключения AI.

В настройках можно указать:

- провайдера;
- модель;
- API-ключ;
- язык интерфейса.

API-ключ хранится локально в пользовательских данных приложения и в UI показывается только в замаскированном виде.

> Если используешь локальную модель через Ollama, внешний API-ключ может быть не нужен.

---

## Структура проекта

```text
kody/
├── main.py                         # точка входа desktop-приложения
├── LICENSE                         # MIT
├── README.md
├── requirements.txt
├── resources/
│   └── kody_icon.svg               # иконка приложения
├── app/
│   ├── data_paths.py               # пути к пользовательским данным
│   ├── platform_ui_language.py     # автоопределение языка UI
│   ├── logging_setup.py
│   ├── storage/
│   │   ├── database.py             # SQLite и SQL-операции
│   │   ├── models.py
│   │   └── config.py               # конфиг приложения
│   ├── runtime/
│   │   └── code_runner.py          # запуск Python-кода
│   ├── ai/
│   │   ├── client.py               # AI-клиент
│   │   ├── providers.py            # провайдеры и endpoints
│   │   ├── mentor_actions.py       # workspace prompt, JSON/text fallback, actions
│   │   └── tutor_context.py
│   └── ui/
│       ├── web_main_window.py      # QMainWindow + bridge
│       ├── onboarding.py
│       ├── app_icon.py
│       └── themes.py
└── app/web/
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.jsx                 # главный Workspace UI
        ├── bridge.js               # вызовы Python bridge
        ├── i18n.js                 # RU/EN строки
        ├── styles.css
        ├── notesPanel.jsx          # Learning Map
        ├── profileModal.jsx
        ├── settingsModal.jsx
        └── workspace/
            └── agentActions.js     # parse/validate/apply suggestedActions
```

---

## Данные на диске

Kody хранит пользовательские данные локально.

На Windows по умолчанию:

```text
%LOCALAPPDATA%\Kody\data\
```

Там могут находиться:

- `kody.db`;
- `workspace_state.json`;
- `learning_map.json`;
- `chat_history.json`;
- `web_profile/` для persistent storage Qt WebEngine.

Путь можно переопределить через переменную окружения:

```text
KODY_DATA_DIR
```

---

## Безопасность и ограничения

Kody запускает пользовательский Python-код локально через subprocess.

Есть базовые меры безопасности:

- таймаут выполнения;
- отдельный процесс;
- AST-проверка и запрет опасных импортов вроде `os`, `subprocess` и похожих;
- отдельный stdout/stderr.

Но это **не полноценная песочница уровня Docker/VM**.

Не запускай в Kody чужой непроверенный код, если не понимаешь, что он делает.

---

## Что больше не является целью

Раньше Kody развивался как приложение с линейными Python-уроками и lesson flow.

Сейчас концепция изменена:

```text
старое: курс Python внутри приложения
новое: Python learning workspace с AI-наставником
```

Уроки, curriculum и lesson pipeline удалены из активного приложения. Kody больше не пытается заменить Stepik, книгу или полноценный курс. Он помогает учиться рядом с любым источником: курсом, видео, книгой, документацией или AI-generated кодом.

---

## Roadmap

### Ближайшее

- улучшить редактор кода;
- добавить больше быстрых действий Kody;
- улучшить Learning Map UI;
- расширить историю изменений карты (поверх текущего Undo для действий AI);
- улучшить объяснение traceback;
- добавить экспорт заметок.

### Позже

- подсветка строки из `hint.line`;
- автопредложения заметок после объяснений;
- режим “маленькое задание по текущей теме”;
- локальные шаблоны кода;
- project mode;
- интеграция с локальными LLM через Ollama;
- сборка `.exe`.

---

## Статус проекта

Kody сейчас находится в стадии **alpha**.

Что уже работает:

- desktop-оболочка;
- встроенный React workspace;
- локальный запуск Python;
- вывод stdout/stderr;
- AI-чат;
- настройки провайдера и модели;
- Learning Map;
- suggested actions с подтверждением;
- RU/EN интерфейс.

Что может меняться:

- структура UI;
- формат хранения заметок;
- prompt Kody;
- список AI actions;
- способ упаковки приложения.

---

## SEO / keywords

Kody is an AI Python tutor, local Python learning workspace, Python code runner with AI assistant, Python IDE for beginners, AI coding mentor, learn Python with AI, Python traceback explainer, AI-powered Python sandbox, local desktop Python trainer, code understanding tool for vibe coders.

Kody — AI-наставник для Python, локальная среда изучения Python, Python-песочница с нейросетью, помощник для изучения программирования, разбор ошибок Python, AI-репетитор по Python, приложение для новичков Python, тренажёр понимания кода.

---

# English

## What is Kody?

**Kody** is a local desktop Python learning workspace with an AI mentor built in.

It is not a traditional course app. Instead, Kody gives you a place to:

- write Python code;
- run it locally;
- inspect stdout and stderr;
- ask an AI mentor what is happening;
- save what you understood, what you are studying, what confused you, and what questions you still have.

Kody is designed for beginners, self-learners, students, and vibe coders who use AI-generated code but want to understand and own it.

## Features

- local Python code editor;
- run Python code from the app;
- stdout/stderr runtime panel;
- AI chat with code/output/error context;
- Learning Map: Understood / Studying / Confused / Questions;
- suggested AI actions with user confirmation;
- local profile and settings;
- RU/EN interface;
- multiple AI provider support through configurable API settings.

## Tech stack

- Python 3.10+
- PyQt6
- Qt WebEngine
- QWebChannel
- SQLite
- React 18
- Vite 6
- OpenAI-like / provider-based AI client architecture

## Install and run

```bash
git clone https://github.com/Danil1ch/kody-ai-python-workspace.git
cd kody-ai-python-workspace
python -m venv .venv
```

Windows:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd app/web
npm install
npm run build
cd ../..
python main.py
```

Linux / macOS:

```bash
source .venv/bin/activate
pip install -r requirements.txt
cd app/web
npm install
npm run build
cd ../..
python main.py
```

## AI setup

Open Kody settings and configure:

- provider;
- model;
- API key;
- UI language.

The API key is stored locally and masked in the UI.

## Project status

Kody is currently in **alpha**.

The core idea is stable: local Python practice + AI mentor + learning map. UI, prompts, agent actions, packaging and editor features may change.

---

## License

This project is licensed under the **MIT License** — see the [`LICENSE`](LICENSE) file.
