# KODY INTERACTIVE PROJECTS PLAN

## Почему это нужно

Без интерактивных работ Kody станет умным учебником. Цель — довести ученика до программ, которые он запускает, чинит и может объяснить.

## Лестница интерактивности

Foundation:
- мини-игр нет;
- урок 10 — чтение простого AI-кода.

Input mini:
- мини-калькулятор.

Flow:
- числовая угадайка.

Data:
- анализатор расходов.

Functions:
- CSV/text parser.

Debug & Decode:
- сломанный AI-скрипт.

Mini Projects:
- Todo CLI;
- File Renamer;
- Text Adventure;
- Bot logic without network;
- Markov text generator.

Final:
- automation: File Renamer;
- apps: Todo CLI;
- understand_ai: Markov Text Generator;
- bots: Telegram Echo Bot / local bot logic;
- curiosity: Text Adventure.

## Нужные блоки движка

- task.write_code
- task.debug_code
- task.decode_code
- project.step
- project.checkpoint

Пока новых блоков нет, specs могут помечать `engine_required: future_*`, но генератор v1 не должен создавать неподдерживаемые JSON.
