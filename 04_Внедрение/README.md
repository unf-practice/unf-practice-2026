# Внедрение GitHub: полный сценарий

Документ описывает развёртывание схемы «с нуля»: организация, шаблон, репозиторий преподавателя, выдача репозитория студенту, пилот на 1–2 студентах и тиражирование на поток. Команды приведены для Git Bash в Windows; в Linux и macOS они работают без изменений, кроме путей.

## Маршрут

| Этап | Раздел | Результат |
|---|---|---|
| 1 | §2 | организация и команды созданы |
| 2 | §3 | локальные staging-копии готовы |
| 3 | §4 | `unf-practice-template` опубликован, Template repository включён |
| 4 | §5 | `unf-practice-2026` опубликован, Issues и Pages работают |
| 5 | §6 | студенческий репозиторий создан и выдан |
| 6 | §7 | пилот пройден, `collect.py` даёт статус `OK` |
| 7 | §8 | схема тиражирована на поток |

## 0. Обозначения

Замените перед выполнением:

| Обозначение | Значение | Пример |
|---|---|---|
| `<org>` | имя организации GitHub | `unf-practice` |
| `<user>` | локальный пользователь Windows | `bela` |
| `<surname>` | фамилия студента латиницей | `ivanov` |
| `<group>` | код группы | `ib01` |
| `<repo>` | URL студенческого репозитория | `https://github.com/ivanov/unf-practice-2026-ivanov-ib01` |

Пути к исходному комплекту:

```bash
PRACTICE="D:/EDTProd/УНФ/МатериалыПрактики_СквознойМикроПроект"
PRACTICE_HTML="D:/EDTProd/УНФ/МатериалыПрактики_СквознойМикроПроект_HTML"
STAGE="/c/Users/<user>/deploy"
```

## 1. Что должно быть готово

- Аккаунт GitHub с правом создавать организацию.
- Git для Windows: `git --version`.
- Python 3.10 или новее: `py --version`. Если команда `python` открывает Microsoft Store, используйте `py`.
- По желанию: GitHub Desktop и GitHub CLI (`gh --version`).
- Согласие студентов на публикацию имени и ссылки на репозиторий. Если согласия нет, используйте никнейм и код группы.
- Решение, где будут жить репозитории студентов:
  - **личные аккаунты** — проще, но rulesets студент настраивает сам, а преподаватель не может их принудительно включить;
  - **организация** — преподаватель управляет доступом и защитой централизованно, но нужно выдавать приглашения.

## 2. Шаг 1. Организация и команды

1. Откройте `https://github.com/organizations/plan` и выберите бесплатный план.
2. Укажите имя организации, например `unf-practice`, контактный адрес и владельца.
3. В настройках организации включите обязательную двухфакторную аутентификацию, если этого требует вуз: **Settings → Authentication security**.
4. Создайте команды: `https://github.com/orgs/<org>/teams → New team`.
   - `teachers` — преподаватели и ассистенты. Участники команды — **Member**, один или несколько ответственных — **Maintainer** команды. Доступ к репозиториям выдаётся отдельно ролью **Admin**.
   - `students-2026` — студенты потока. Доступ к репозиторию преподавателя — **Read**; к своим репозиториям — по выбранному варианту.
5. Если студенты входят в организацию, задайте базовые права: **Organization Settings → Member privileges → Base permissions → Read**. Если репозитории студентов на личных аккаунтах, базовые права можно оставить **None**.
6. Проверьте состав команд: **People → Teams → команда → Members**.

Важно: роль внутри команды (**Member/Maintainer**) не равна роли на репозиторий (**Read/Triage/Write/Maintain/Admin**). Для работы схемы нужны именно права на репозитории:

- `teachers` — **Admin** на `unf-practice-template` и `unf-practice-2026`;
- `students-2026` — **Read** на `unf-practice-2026`, но не на шаблон;
- студент — **Admin** или **Maintain** только на своём репозитории.

## 3. Шаг 2. Подготовка локальных копий

Не инициализируйте Git в исходном комплекте: рядом могут лежать другие материалы. Сделайте отдельные staging-копии.

```bash
mkdir -p "$STAGE/unf-practice-template" "$STAGE/unf-practice-2026"
cp -R "$PRACTICE/GitHub_шаблон/." "$STAGE/unf-practice-template"
cp -R "$PRACTICE/GitHub_преподаватель/." "$STAGE/unf-practice-2026"
```

Скопируйте в репозиторий преподавателя задание и HTML-методичку:

```bash
cd "$STAGE/unf-practice-2026"
cp "$PRACTICE/Программа_практики.md" \
   "$PRACTICE/Приложение_А_Промпт_ИИ_Заказчика.md" \
   "$PRACTICE/README.md" \
   "$PRACTICE/Выступление_на_кафедре.md" \
   "$PRACTICE/GitHub_шаблон/ИНСТРУКЦИЯ.md" \
   00_Задание/
cp -R "$PRACTICE_HTML/." docs/
```

Проверьте, что скрытые каталоги скопированы:

```bash
ls -la "$STAGE/unf-practice-template/.github/workflows"
ls -la "$STAGE/unf-practice-2026/.github/ISSUE_TEMPLATE"
ls "$STAGE/unf-practice-2026/docs/index.html"
```

Если `docs/index.html` отсутствует, GitHub Pages откроет не методичку, а список файлов. Скопируйте HTML-комплект целиком.

## 4. Шаг 3. Репозиторий шаблона `unf-practice-template`

### 4.1. Создание пустого репозитория

1. Откройте `https://github.com/new`.
2. Owner — `<org>`, имя — `unf-practice-template`, видимость — **Public**.
3. Не включайте **Add a README file**, **Add .gitignore** и **Choose a license**: они создадут коммит, с которым потом придётся сливать историю.

### 4.2. Загрузка файлов

Рекомендуемый способ — Git CLI:

```bash
cd "$STAGE/unf-practice-template"
git init -b main
git add .
git commit -m "Шаблон практики: версия 1"
git remote add origin https://github.com/<org>/unf-practice-template.git
git push -u origin main
```

Если `git init` сообщает, что репозиторий уже существует, проверьте `git status` и `git remote -v`: возможно, staging-копия попала внутрь другого репозитория. Не создавайте вложенный репозиторий.

При первом push GitHub попросит авторизацию. Пароль от аккаунта не подходит: используйте Git Credential Manager, вход через браузер или personal access token.

Альтернативы:

- **GitHub Desktop**: Add Local Repository → выбрать staging-папку → Publish repository → снять **Keep this code private**.
- **Веб-интерфейс**: загрузить файлы через **Add file → Upload files**. Скрытый каталог `.github` веб-загрузкой может не перенестись; в этом случае workflow не появится, и Actions не заработает.

### 4.3. Настройки шаблона

1. **Settings → General → Template repository** — включить. Без этого кнопка **Use this template** не появится.
2. **Settings → Actions → General**:
   - Actions permissions: **Allow all actions and reusable workflows**;
   - Workflow permissions: **Read repository contents and packages permissions**.
3. **Settings → Rules → Rulesets → New branch ruleset**:
   - name: `protect-main`;
   - target: `main`;
   - enforcement: **Active**;
   - rules: **Restrict deletions**, **Block force pushes**;
   - bypass list: команда `teachers` или администраторы организации.
4. При доступности tag rulesets создайте ruleset для `template-*`:
   - rules: **Restrict updates**, **Restrict deletions**;
   - bypass: `teachers`.

Прямые push в `main` остаются разрешёнными: студент не работает через pull request. Запрещается только переписывание истории и удаление ветки.

### 4.4. Версия шаблона

```bash
cd "$STAGE/unf-practice-template"
git tag -a template-v1 -m "Шаблон практики: версия 1"
git push origin template-v1
```

Зафиксированная версия нужна, чтобы понимать, из какого шаблона создан репозиторий студента. Не меняйте шаблон в середине спринта без объявления.

### 4.5. Проверка

1. Откройте репозиторий на GitHub. Должны быть видны 15 каталогов, `README.md`, `ИНСТРУКЦИЯ.md`, `SUBMISSION.md`, `scripts/`, `.github/`, `LICENSE`.
2. Убедитесь, что кнопка **Use this template** доступна.
3. Откройте **Actions → Проверка структуры и содержания**. Первый запуск на шаблоне может быть красным: в шаблоне остались незаполненные места, и `validate.py` сообщает об ошибках. Это нормально; студенческий репозиторий проверяется после заполнения.
4. Если Actions не запустился, проверьте, что workflow лежит в `.github/workflows/validate.yml` и Actions разрешены в настройках.

## 5. Шаг 4. Репозиторий преподавателя `unf-practice-2026`

### 5.1. Создание и загрузка

1. Создайте пустой публичный репозиторий `unf-practice-2026` в организации, без README.
2. Загрузите staging-копию:

```bash
cd "$STAGE/unf-practice-2026"
git init -b main
git add .
git commit -m "Репозиторий преподавателя: практика 2026"
git remote add origin https://github.com/<org>/unf-practice-2026.git
git push -u origin main
```

3. Проверьте состав:

```bash
ls 00_Задание
ls 03_Проверка
ls scripts
ls .github/ISSUE_TEMPLATE
ls docs/index.html
```

В `00_Задание` должны быть `Программа_практики.md`, `Приложение_А_Промпт_ИИ_Заказчика.md`, `README.md`, `Выступление_на_кафедре.md`, `ИНСТРУКЦИЯ.md`.

### 5.2. Issues и Pages

1. **Settings → General → Features** — включить **Issues**. Discussions — по желанию.
2. **Settings → Pages**:
   - Source: **Deploy from a branch**;
   - Branch: `main`, folder `/docs`;
   - Save.
3. Дождитесь сборки и откройте выданный URL. Точка входа — `index.html`; если открылся список файлов, проверьте, что HTML-комплект скопирован в `docs/`, а не только `docs/README.md`.

### 5.3. Метки

Создайте в **Issues → Labels**:

| Метка | Назначение |
|---|---|
| `сдача` | заявка на проверку среза |
| `sprint-1` … `sprint-4` | номер контрольной точки |
| `принято` | срез принят |
| `доработка` | требуется исправление |
| `вопрос` | организационный вопрос |

Через GitHub CLI:

```bash
gh label create "сдача" --color "0E8A16" --description "Сдача контрольной точки" --force
gh label create "sprint-1" --color "1D76DB" --description "Спринт 1" --force
gh label create "sprint-2" --color "1D76DB" --description "Спринт 2" --force
gh label create "sprint-3" --color "1D76DB" --description "Спринт 3" --force
gh label create "sprint-4" --color "1D76DB" --description "Спринт 4" --force
gh label create "принято" --color "0E8A16" --description "Срез принят" --force
gh label create "доработка" --color "D93F0B" --description "Требуется исправление" --force
gh label create "вопрос" --color "FBCA04" --description "Организационный вопрос" --force
```

Если `gh` не установлен, создайте метки вручную; имена должны совпадать с шаблоном issue.

### 5.4. Милестоуны

**Issues → Milestones → New milestone**:

- `Спринт 1` — дата контрольной точки 1;
- `Спринт 2` — дата контрольной точки 2;
- `Спринт 3` — дата контрольной точки 3;
- `Спринт 4` — дата защиты.

Милестоун помогает видеть, сколько заявок пришло и сколько проверено. Срок сдачи фиксируется по времени issue, а не по дате коммита.

### 5.5. Защита ветки и тегов

Для репозитория преподавателя достаточно защитить `main`:

- **Settings → Rules → Rulesets → New branch ruleset**;
- target `main`, rules **Restrict deletions** и **Block force pushes**;
- bypass: `teachers`.

Теги `sprint-*` в репозитории преподавателя не создаются; они живут в студенческих репозиториях. Защита тегов настраивается там.

### 5.6. Проверка шаблона issue

1. Откройте **Issues → New issue**.
2. Убедитесь, что появился шаблон **Сдача спринта**.
3. Проверьте поля: ФИО, группа, репозиторий, спринт, тег, SHA, чек-лист самопроверки, комментарий.
4. Проверьте, что автоматически подставляется метка `сдача`.
5. Создайте тестовый issue, убедитесь, что он отображается в списке, и закройте его.
6. Если шаблон не появился, проверьте путь `.github/ISSUE_TEMPLATE/сдача-спринта.md` и что файл попал в репозиторий.

### 5.7. Проверка скриптов

Из корня репозитория преподавателя:

```bash
py -m py_compile scripts/validate.py scripts/check_history.py scripts/collect.py
py scripts/validate.py --help
py scripts/check_history.py --help
py scripts/collect.py --help
```

Сравните копии скриптов с шаблоном:

```bash
md5sum "$PRACTICE/GitHub_шаблон/scripts/validate.py" scripts/validate.py
md5sum "$PRACTICE/GitHub_шаблон/scripts/check_history.py" scripts/check_history.py
```

Контрольные суммы должны совпадать. В Windows без `md5sum` используйте:

```bash
certutil -hashfile scripts/validate.py MD5
certutil -hashfile "$PRACTICE/GitHub_шаблон/scripts/validate.py" MD5
```

Полноценная проверка успешного сценария делается на пилотном репозитории: на шаблоне валидатор ожидаемо найдёт незаполненные артефакты.

## 6. Шаг 5. Выдача репозитория студенту

### 6.1. Вариант A: личный аккаунт студента

1. Студент открывает `https://github.com/<org>/unf-practice-template`.
2. Нажимает **Use this template → Create a new repository**.
3. Владелец — личный аккаунт, имя — `unf-practice-2026-<surname>-<group>`, видимость — **Public**.
4. Создаёт репозиторий и открывает его в GitHub Desktop.
5. Преподаватель проверяет имя, владельца и видимость, затем добавляет строку в `students.csv`:

```csv
student,group,repo
Иванов Иван,ИБ-01,https://github.com/ivanov/unf-practice-2026-ivanov-ib01
```

6. Студент заполняет `README.md` и работает по `ИНСТРУКЦИЯ.md`.

Защита в личном репозитории:

- студент может сам создать branch ruleset на `main` (**Settings → Rules → Rulesets**): **Restrict deletions**, **Block force pushes**;
- tag ruleset на `sprint-*` доступен не на всех планах; если его нет, защиту обеспечивает `check_history.py` и правило «не переписывать историю»;
- преподаватель не может принудительно включить ruleset в личном репозитории. Если защита обязательна, используйте вариант B.

### 6.2. Вариант B: репозиторий в организации

1. Преподаватель открывает шаблон → **Use this template → Create a new repository**, owner — `<org>`, имя по той же схеме, видимость **Public**.
2. **Settings → Collaborators and teams → Add people** — пригласить студента с ролью **Admin** или **Maintain**.
3. Преподаватель сохраняет за собой **Admin**, чтобы восстановить доступ при потере аккаунта.
4. Студент принимает приглашение.
5. Rulesets настраиваются на уровне организации или репозитория и действуют принудительно.

Не выдавайте студенту права на `unf-practice-template` и `unf-practice-2026`.

## 7. Шаг 6. Пилот на 1–2 студентах

Цель пилота — проверить не только скрипты, но и весь маршрут: создание репозитория, загрузка, тег, issue, сбор отчёта. Проводите пилот до выдачи задания всей группе.

### 7.1. Подготовка преподавателя

- [ ] Организация и команды созданы.
- [ ] `unf-practice-template` опубликован, Template repository включён.
- [ ] `unf-practice-2026` опубликован, Issues и Pages работают.
- [ ] Метки `сдача`, `sprint-1`…`sprint-4`, `принято`, `доработка`, `вопрос` созданы.
- [ ] Шаблон issue открывается.
- [ ] `students.csv` создан из `students.example.csv`.
- [ ] `submissions.csv` создан из `submissions.example.csv`.
- [ ] Скрипты компилируются, копии совпадают.

### 7.2. Действия студента

1. Создать репозиторий из шаблона, заполнить карточку `README.md`.
2. Сделать первый коммит:

```bash
git add README.md
git commit -m "Спринт 1: карточка проекта"
git push
```

3. Загрузить артефакты спринта 1 по карте репозитория.
4. Сделать ещё не менее двух коммитов в разные дни, например:

```bash
git add 01_Устав 02_Интервью
git commit -m "Спринт 1: устав и лог интервью"
git push
```

5. Проверить **Actions → Summary** и устранить ошибки.
6. Поставить аннотированный тег и отправить его:

```bash
git tag -a sprint-1 -m "Спринт 1: обследование"
git push origin sprint-1
```

7. Получить полный SHA:

```bash
git rev-parse "sprint-1^{commit}"
```

8. Открыть issue в `unf-practice-2026` по шаблону «Сдача спринта» и заполнить все поля.

Начальный коммит, созданный GitHub при копировании шаблона, не считается работой студента: для спринта 1 нужны три собственных коммита.

### 7.3. Действия преподавателя

1. Проверить, что репозиторий публичный, имя соответствует схеме, карточка заполнена.
2. Проверить тег в отдельном клоне:

```bash
git clone <repo> "$STAGE/pilot-repo"
git -C "$STAGE/pilot-repo" cat-file -t sprint-1
git -C "$STAGE/pilot-repo" rev-parse "sprint-1^{commit}"
```

`cat-file -t` должен вернуть `tag` (аннотированный тег), а не `commit`. SHA из второй команды должен совпадать с SHA в issue.

3. Открыть **Actions → Проверка структуры и содержания → последний запуск → Summary**. Ошибки нужно разобрать; предупреждения допустимы.
4. Добавить строку в `submissions.csv`:

```csv
student,repo,sprint,tag,sha,submitted_at
Иванов Иван,https://github.com/ivanov/unf-practice-2026-ivanov-ib01,1,sprint-1,<полный-sha>,2026-09-25T18:00:00+03:00
```

5. Запустить сбор из корня репозитория преподавателя:

```bash
py scripts/collect.py --submissions submissions.csv --report report.md
```

Ожидаемый вывод:

```text
Проверено: 1, ошибок: 0. Отчёт: report.md
```

В отчёте:

- статус `OK`;
- `validate.py`: `Итог: ошибок 0`;
- `check_history.py`: `Коммитов в срезе: 3`, `История корректна`.

6. Сохранить зеркало среза:

```bash
mkdir -p archive
git clone --mirror <repo> archive/<surname>-sprint-1.git
```

Каталог `archive/` исключён из Git: зеркала хранятся локально или на внешнем носителе и не коммитятся.

7. Написать в issue результат проверки без оценки: «Срез принят в проверку», «Требуется доработка: …». Оценка остаётся в ведомости.

### 7.4. Критерии успешного пилота

- [ ] Студент создал репозиторий из шаблона, а не через Fork.
- [ ] Репозиторий публичный, имя и владелец соответствуют схеме.
- [ ] `README.md` заполнен.
- [ ] В срезе не менее трёх собственных коммитов; начальный коммит шаблона не учтён.
- [ ] Тег аннотированный и указывает на коммит с артефактами.
- [ ] Actions показывает 0 ошибок (предупреждения допустимы).
- [ ] Issue содержит репозиторий, спринт, тег и полный SHA.
- [ ] SHA в issue совпадает с SHA тега.
- [ ] `collect.py` завершился с кодом 0 и статусом `OK`.
- [ ] Зеркало среза сохранено в `archive/`.

### 7.5. Если что-то пошло не так

| Симптом | Причина | Действие |
|---|---|---|
| Кнопки **Use this template** нет | В шаблоне не включён Template repository | Settings → General → Template repository |
| Actions не запускается | Workflow не попал в репозиторий или Actions выключены | Проверить `.github/workflows/validate.yml`; Settings → Actions → General |
| `cat-file -t` вернул `commit` | Тег лёгкий, а не аннотированный | Создать новый тег `sprint-1-fix` через `git tag -a`; исходный не удалять; указать новый тег в `submissions.csv` |
| «2 коммит(ов), требуется не менее 3» | Студент сделал слишком мало коммитов | Добавить коммиты и новый тег `sprint-1-fix`; защищённый тег не двигать; обновить тег в `submissions.csv` |
| SHA в issue не совпадает | В issue скопирован SHA другого коммита | Взять SHA из `git rev-parse "sprint-1^{commit}"` и исправить заявку |
| Для спринта 2 «не найден тег предыдущего спринта» | Потерян или не отправлен `sprint-1` | Восстановить тег или зафиксировать ситуацию; без предыдущего тега история среза не проверяется |
| `python` открывает Microsoft Store | Установлена заглушка Windows | Использовать `py` |
| `collect.py` не может создать worktree | Остался каталог от предыдущего запуска | Удалить `.collect/work` и повторить |
| Ruleset не даёт преподавателю исправить тег | `teachers` не в bypass list | Добавить команду в bypass list ruleset |
| Pages показывает список файлов | В `docs/` нет `index.html` | Скопировать HTML-комплект целиком |

## 8. Шаг 7. Тиражирование на поток

1. Сформируйте `students.csv` по ростеру; проверьте, что у всех есть аккаунты GitHub.
2. Отправьте студентам одно сообщение:
   - ссылку на `unf-practice-template`;
   - ссылку на `ИНСТРУКЦИЯ.md`;
   - правило именования репозитория;
   - срок первой контрольной точки;
   - требование публичности репозитория.
3. Попросите студентов создать репозитории самостоятельно (вариант A) или создайте их централизованно (вариант B).
4. Внесите ссылки в `students.csv` и проверьте выборку: нет ли репозиториев с одинаковыми именами, закрытых репозиториев, форков.
5. За неделю до срока проверьте:
   - есть ли у студентов коммиты;
   - открывается ли Actions;
   - заполнена ли карточка.
6. Принимайте сдачи по issue, а не по устным сообщениям. Время сдачи — время issue.
7. После каждой контрольной точки пополняйте `archive/` зеркалами.
8. При изменении требований действуйте по регламенту из `02_Инструкции/README.md`: новая версия шаблона, объявление, ручное обновление существующих репозиториев.

## 9. Приложение А. Чек-лист настроек

Организация:

- [ ] Организация создана, 2FA включена при необходимости.
- [ ] Команды `teachers` и `students-2026` созданы.
- [ ] `teachers` имеет Admin на шаблон и репозиторий преподавателя.
- [ ] Студенты не имеют прав на шаблон и репозиторий преподавателя.

Шаблон:

- [ ] Репозиторий публичный.
- [ ] Все файлы и скрытые каталоги загружены.
- [ ] Template repository включён.
- [ ] Actions разрешены, workflow permissions — Read.
- [ ] `main` защищён от удаления и force-push.
- [ ] Тег `template-v1` создан.

Репозиторий преподавателя:

- [ ] Issues включены.
- [ ] Pages собирается из `main`/`docs`, `index.html` открывается.
- [ ] Метки и милестоуны созданы.
- [ ] Шаблон issue открывается и содержит все поля.
- [ ] Скрипты компилируются, копии совпадают.
- [ ] `students.csv` и `submissions.csv` созданы, но не коммитятся.

Пилот:

- [ ] Репозиторий создан из шаблона.
- [ ] Три собственных коммита.
- [ ] Аннотированный тег.
- [ ] Actions без ошибок.
- [ ] Issue заполнен.
- [ ] `collect.py` — статус `OK`.
- [ ] Зеркало сохранено.

## 10. Приложение Б. Шпаргалка команд

```bash
# Проверка инструментов
git --version
py --version

# Публикация шаблона
cd "$STAGE/unf-practice-template"
git init -b main
git add .
git commit -m "Шаблон практики: версия 1"
git remote add origin https://github.com/<org>/unf-practice-template.git
git push -u origin main

# Публикация репозитория преподавателя
cd "$STAGE/unf-practice-2026"
git init -b main
git add .
git commit -m "Репозиторий преподавателя: практика 2026"
git remote add origin https://github.com/<org>/unf-practice-2026.git
git push -u origin main

# Проверка скриптов
py -m py_compile scripts/validate.py scripts/check_history.py scripts/collect.py
py scripts/validate.py --help
py scripts/check_history.py --help
py scripts/collect.py --help

# Сбор сдач
py scripts/collect.py --submissions submissions.csv --report report.md

# Архив среза
git clone --mirror <repo> archive/<surname>-sprint-1.git
```
