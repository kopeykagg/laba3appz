# Документація до проєкту "Бібліотека контенту" (Варіант 2)

## Огляд
Проєкт реалізує багатошаровий REST API застосунок для керування бібліотекою контенту з використанням FastAPI та принципів чистої архітектури. Застосунок підтримує повний CRUD (Create, Read, Update, Delete) функціонал та пошук для різних типів контенту: книг, відео, аудіо та документів. Архітектура проєкту дотримується принципу розділення відповідальностей між шарами: Presentation (API), Business Logic (Services), Data Access (Repositories) та Domain Models.

## Структура каталогу
```
content_library/
    /api
        __init__.py          # Ініціалізація пакету API
        dto.py                # Pydantic моделі для валідації запитів/відповідей
        endpoints.py          # FastAPI роутери та HTTP endpoints
    /services
        __init__.py           # Ініціалізація пакету сервісів
        interfaces.py         # Абстрактні інтерфейси для сервісів
        content_service.py    # Реалізація бізнес-логіки
    /repositories
        __init__.py           # Ініціалізація пакету репозиторіїв
        interfaces.py         # Абстрактні інтерфейси для репозиторіїв
        memory_repository.py  # In-memory реалізація сховища даних
    /models
        __init__.py           # Ініціалізація пакету моделей
        content.py            # Доменні моделі даних (ContentItem, Book, Video, Audio, Document)
    dependencies.py           # Функції Dependency Injection
    main.py                   # Головний файл FastAPI додатку
    __init__.py               # Ініціалізація головного пакету
```

## Шар 1. Доменні моделі (`/models/content.py`)

**Мета.** Визначити базові структури даних, що представляють сутності в системі. Моделі не залежать від зовнішніх бібліотек (окрім стандартних), що дозволяє легко тестувати та повторно використовувати їх у різних контекстах.

### Клас `ContentItem`
Базовий клас для всіх типів контенту, реалізований як dataclass.

**Поля:**
- `id: str` — унікальний ідентифікатор елемента (UUID)
- `title: str` — назва контенту
- `format: str` — тип контенту ('book', 'video', 'audio', 'document')
- `location: str` — шлях до файлу або URL

**Метод `__post_init__()`:**
- Автоматично генерує UUID для `id`, якщо він не був наданий при створенні
- Використовує `uuid.uuid4()` для генерації унікальних ідентифікаторів

**Принцип роботи:** Dataclass автоматично генерує конструктор, методи `__eq__`, `__repr__` та інші, що спрощує роботу з об'єктами.

### Клас `Book(ContentItem)`
Спеціалізований клас для книг, успадковує `ContentItem`.

**Додаткові поля:**
- `author: str` — автор книги (обов'язкове поле)
- `isbn: str | None` — ISBN номер (опціональне)

**Метод `__post_init__()`:**
- Викликає `super().__post_init__()` для генерації ID
- Автоматично встановлює `format = "book"`

**Приклад використання:**
```python
book = Book(
    id="",
    title="Python Programming",
    location="/books/python.pdf",
    author="John Doe",
    isbn="1234567890"
)
# id буде автоматично згенеровано, format = "book"
```

### Клас `Video(ContentItem)`
Спеціалізований клас для відео контенту.

**Додаткові поля:**
- `duration_seconds: int` — тривалість у секундах (обов'язкове)
- `resolution: str | None` — роздільність відео, наприклад "1080p" (опціональне)

**Метод `__post_init__()`:**
- Встановлює `format = "video"`

### Клас `Audio(ContentItem)`
Спеціалізований клас для аудіо контенту.

**Додаткові поля:**
- `artist: str` — виконавець (обов'язкове)
- `album: str | None` — альбом (опціональне)
- `duration_seconds: int` — тривалість у секундах (обов'язкове)

**Метод `__post_init__()`:**
- Встановлює `format = "audio"`

### Клас `Document(ContentItem)`
Спеціалізований клас для документів. Не має додаткових полів, використовує тільки базові поля з `ContentItem`.

**Метод `__post_init__()`:**
- Встановлює `format = "document"`

**Принцип поліморфізму:** Всі класи успадковують від `ContentItem`, що дозволяє зберігати різні типи контенту в одній колекції та обробляти їх уніфіковано через базовий клас.

## Шар 2. Рівень доступу до даних (`/repositories/`)

**Мета.** Інкапсулювати логіку роботи зі сховищем даних, надаючи абстракцію над конкретною реалізацією (in-memory, база даних, файлова система тощо).

### Інтерфейс `IContentRepository` (`interfaces.py`)

Абстрактний базовий клас, що визначає контракт для репозиторіїв контенту. Використовує `abc.ABC` та декоратор `@abstractmethod` для забезпечення того, що всі методи мають бути реалізовані в похідних класах.

**Методи:**
- `get_by_id(item_id: str) -> ContentItem | None` — отримати елемент за ID, повертає `None`, якщо не знайдено
- `get_all() -> list[ContentItem]` — отримати всі елементи
- `search(query: str) -> list[ContentItem]` — пошук по title, author (для Book), artist (для Audio)
- `add(item: ContentItem) -> ContentItem` — додати новий елемент
- `update(item_id: str, updated_item: ContentItem) -> ContentItem | None` — оновити існуючий елемент
- `delete(item_id: str) -> bool` — видалити елемент, повертає `True` при успіху

**Принцип Dependency Inversion:** Вищі рівні (сервіси) залежать від абстракції (`IContentRepository`), а не від конкретної реалізації, що дозволяє легко замінювати сховище даних.

### Реалізація `InMemoryContentRepository` (`memory_repository.py`)

In-memory реалізація репозиторію, що зберігає дані у словнику Python під час роботи застосунку.

**Поле `_storage`:**
- Тип: `dict[str, ContentItem]`
- Ключ: ID елемента (str)
- Значення: об'єкт `ContentItem` або його похідний клас

**Метод `get_by_id()`:**
- Використовує `dict.get()`, що повертає `None` для неіснуючих ключів
- Складність: O(1) завдяки хеш-таблиці

**Метод `get_all()`:**
- Повертає список всіх значень зі словника через `list(self._storage.values())`
- Складність: O(n), де n — кількість елементів

**Метод `search()`:**
- Реалізує простий пошук по підрядку (case-insensitive)
- Алгоритм:
  1. Перетворює запит у нижній регістр
  2. Проходить по всіх елементах у сховищі
  3. Перевіряє входження запиту в `title` (для всіх типів)
  4. Для `Book` перевіряє `author`
  5. Для `Audio` перевіряє `artist`
  6. Використовує `isinstance()` для перевірки типу
- Складність: O(n*m), де n — кількість елементів, m — довжина рядка

**Метод `add()`:**
- Генерує UUID для елемента, якщо `id` порожній
- Зберігає елемент у словнику під ключем `item.id`
- Повертає доданий елемент
- Складність: O(1)

**Метод `update()`:**
- Перевіряє існування елемента за ID
- Оновлює ID оновленого елемента (для збереження консистентності)
- Замінює елемент у словнику
- Повертає `None`, якщо елемент не знайдено
- Складність: O(1)

**Метод `delete()`:**
- Використовує `del` для видалення зі словника
- Повертає `True` при успішному видаленні, `False` якщо елемент не знайдено
- Складність: O(1)

**Обмеження:** Дані зберігаються тільки в пам'яті, тому втрачаються після перезапуску застосунку. Для production-середовища потрібна реалізація з персистентним сховищем (база даних, файли тощо).

## Шар 3. Рівень бізнес-логіки (`/services/`)

**Мета.** Інкапсулювати бізнес-логіку та правила обробки даних, відокремлюючи їх від логіки доступу до даних та представлення.

### Інтерфейс `IContentService` (`interfaces.py`)

Абстрактний інтерфейс для сервісу контенту, що визначає методи бізнес-логіки.

**Методи (аналогічні до репозиторію, але на рівні бізнес-логіки):**
- `get_content_by_id(item_id: str) -> ContentItem | None`
- `get_all_content() -> list[ContentItem]`
- `search_content(query: str) -> list[ContentItem]`
- `create_content(item: ContentItem) -> ContentItem`
- `update_content(item_id: str, updated_item: ContentItem) -> ContentItem | None`
- `delete_content(item_id: str) -> bool`

**Принцип:** Інтерфейс дозволяє легко замінювати реалізацію сервісу (наприклад, для тестування або додавання кешування).

### Реалізація `ContentService` (`content_service.py`)

Конкретна реалізація сервісу, що делегує операції репозиторію.

**Конструктор `__init__(repo: IContentRepository)`:**
- Приймає репозиторій через Dependency Injection
- Зберігає посилання в `self._repo`
- Дозволяє легко замінювати репозиторій (наприклад, для тестування)

**Методи:**
Всі методи сервісу просто викликають відповідні методи репозиторію. Це може здатися надлишковим, але надає можливість:
- Додавати валідацію бізнес-правил
- Логування операцій
- Транзакції
- Кешування
- Обробку помилок на рівні бізнес-логіки

**Приклад майбутнього розширення:**
```python
def create_content(self, item: ContentItem) -> ContentItem:
    # Валідація бізнес-правил
    if item.title.strip() == "":
        raise ValueError("Title cannot be empty")
    # Логування
    logger.info(f"Creating content: {item.title}")
    # Делегування репозиторію
    return self._repo.add(item)
```

**Принцип Single Responsibility:** Сервіс відповідає тільки за бізнес-логіку, не змішуючи її з логікою доступу до даних або HTTP-обробкою.

## Шар 4. Рівень представлення (`/api/`)

**Мета.** Надати HTTP API для взаємодії з застосунком, обробляти запити клієнтів та валідувати вхідні дані.

### DTOs (Data Transfer Objects) (`dto.py`)

Pydantic моделі для валідації та серіалізації даних на рівні API. Відокремлені від доменних моделей для забезпечення гнучкості та безпеки.

**Клас `ContentItemBase`:**
- Базова схема з обов'язковими полями: `title`, `format`, `location`
- Використовується як база для інших DTO

**Клас `ContentItemCreate(ContentItemBase)`:**
- Схема для створення нового контенту
- Містить всі можливі поля як опціональні (`Optional`)
- Поля: `author`, `isbn`, `duration_seconds`, `resolution`, `artist`, `album`
- Pydantic автоматично валідує типи даних при десеріалізації JSON

**Клас `ContentItemView(ContentItemCreate)`:**
- Схема для відображення контенту (відповіді API)
- Додає поле `id: str`
- `Config.from_attributes = True` дозволяє створювати з доменних моделей

**Принцип:** DTOs забезпечують валідацію на рівні API та захищають внутрішню структуру даних від змін у зовнішньому API.

### Endpoints (`endpoints.py`)

FastAPI роутер з HTTP endpoints для керування контентом.

**Роутер:**
- Префікс: `/api/content`
- Тег: `"Content"` (для групування в Swagger документації)

**Функція `_dto_to_model(dto: ContentItemCreate, item_id: str | None) -> ContentItem`:**
- Конвертує DTO в доменну модель
- Визначає тип контенту за полем `format`
- Валідує обов'язкові поля для кожного типу:
  - `Book`: вимагає `author`
  - `Video`: вимагає `duration_seconds`
  - `Audio`: вимагає `artist` та `duration_seconds`
  - `Document`: не має додаткових вимог
- Генерує відповідний клас (`Book`, `Video`, `Audio`, `Document`)
- Викидає `HTTPException` з кодом 400 при невалідних даних

**Функція `_model_to_dto(model: ContentItem) -> ContentItemView`:**
- Конвертує доменну модель в DTO для відповіді
- Створює словник з усіма можливими полями (заповнює `None` для невідповідних)
- Заповнює специфічні поля залежно від типу (`isinstance()`)
- Повертає `ContentItemView` об'єкт

**Endpoint `GET /api/content/`:**
- Отримує всі елементи через `service.get_all_content()`
- Конвертує кожен елемент в DTO
- Повертає список `List[ContentItemView]`
- Статус: 200 OK

**Endpoint `GET /api/content/{item_id}`:**
- Отримує елемент за ID через `service.get_content_by_id()`
- Викидає `HTTPException` з кодом 404, якщо не знайдено
- Повертає `ContentItemView`
- Статус: 200 OK або 404 Not Found

**Endpoint `GET /api/content/search?query={query}`:**
- Приймає параметр запиту `query` через `Query(...)`
- Виконує пошук через `service.search_content()`
- Повертає список знайдених елементів
- Статус: 200 OK

**Endpoint `POST /api/content/`:**
- Приймає `ContentItemCreate` в тілі запиту
- Конвертує DTO в модель через `_dto_to_model()`
- Створює елемент через `service.create_content()`
- Повертає створений елемент як `ContentItemView`
- Статус: 201 Created

**Endpoint `PUT /api/content/{item_id}`:**
- Перевіряє існування елемента
- Конвертує DTO в модель з переданим `item_id`
- Оновлює через `service.update_content()`
- Викидає 404, якщо елемент не знайдено
- Повертає оновлений елемент
- Статус: 200 OK або 404 Not Found

**Endpoint `DELETE /api/content/{item_id}`:**
- Видаляє елемент через `service.delete_content()`
- Викидає 404, якщо елемент не знайдено
- Повертає `{"success": True}`
- Статус: 200 OK або 404 Not Found

**Dependency Injection:**
- Всі endpoints використовують `Depends(get_service)` для отримання сервісу
- FastAPI автоматично викликає `get_service()` та передає результат як параметр
- Забезпечує ізоляцію та тестованість endpoints

## Dependency Injection (`dependencies.py`)

**Мета.** Налаштувати залежності між компонентами та забезпечити їх ізоляцію.

**Функція `get_repository() -> IContentRepository`:**
- Декоратор `@lru_cache` робить функцію синглтоном (повертає той самий екземпляр)
- Створює та повертає `InMemoryContentRepository()`
- Викликається один раз при першому запиті, далі повертає кешований екземпляр

**Функція `get_service(repo: IContentRepository = Depends(get_repository)) -> IContentService`:**
- Використовує FastAPI `Depends()` для автоматичного отримання репозиторію
- Декоратор `@lru_cache` робить сервіс синглтоном
- Створює `ContentService(repo)` з інжектованим репозиторієм
- Забезпечує, що всі endpoints використовують той самий екземпляр сервісу та репозиторію

**Принцип:** DI дозволяє легко замінювати компоненти (наприклад, для тестування) та забезпечує правильне управління життєвим циклом об'єктів.

## Головний файл (`main.py`)

**Мета.** Ініціалізувати FastAPI додаток та зареєструвати роутери.

**Створення додатку:**
```python
app = FastAPI(title="Content Library API", version="1.0.0")
```
- Створює екземпляр FastAPI
- Налаштовує метадані для Swagger документації

**Реєстрація роутера:**
```python
app.include_router(content_router)
```
- Підключає роутер з endpoints до головного додатку
- Всі маршрути з `/api/content` стають доступними

**Root endpoint:**
```python
@app.get("/")
async def root():
    return {"message": "Welcome to Content Library API"}
```
- Простий endpoint для перевірки роботи сервера
- Повертає привітальне повідомлення

## Потік обробки запиту

1. **Клієнт надсилає HTTP запит** (наприклад, `POST /api/content/` з JSON тілом)

2. **FastAPI обробляє запит:**
   - Валідує JSON через Pydantic (`ContentItemCreate`)
   - Знаходить відповідний endpoint

3. **Endpoint виконується:**
   - FastAPI викликає `get_service()` через DI
   - `get_service()` викликає `get_repository()` (якщо ще не викликався)
   - Створюються/отримуються екземпляри сервісу та репозиторію

4. **Конвертація DTO → Model:**
   - `_dto_to_model()` конвертує `ContentItemCreate` в `Book`/`Video`/`Audio`/`Document`
   - Валідує обов'язкові поля

5. **Бізнес-логіка:**
   - Endpoint викликає `service.create_content(model)`
   - Сервіс делегує `repo.add(item)`

6. **Збереження:**
   - Репозиторій генерує UUID (якщо потрібно)
   - Зберігає в `_storage` словнику

7. **Конвертація Model → DTO:**
   - `_model_to_dto()` конвертує модель в `ContentItemView`

8. **Відповідь:**
   - FastAPI серіалізує DTO в JSON
   - Повертає HTTP 201 Created з тілом відповіді

## Запуск застосунку

### Встановлення залежностей:
```bash
pip install -r requirements.txt
```

### Запуск сервера:

**Варіант 1 (рекомендовано):**
```bash
python start_server.py
```

**Варіант 2:**
```bash
python run.py
```

**Варіант 3:**
```bash
python -m uvicorn content_library.main:app --host 127.0.0.1 --port 8000 --reload
```

**Варіант 4 (Windows):**
```bash
start.bat
```

### Доступ до API:
- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Приклади використання API

### Створення книги:
```bash
POST http://localhost:8000/api/content/
Content-Type: application/json

{
  "title": "Python Programming",
  "format": "book",
  "location": "/books/python.pdf",
  "author": "John Doe",
  "isbn": "1234567890"
}
```

### Створення відео:
```bash
POST http://localhost:8000/api/content/
Content-Type: application/json

{
  "title": "Python Tutorial",
  "format": "video",
  "location": "/videos/python.mp4",
  "duration_seconds": 3600,
  "resolution": "1080p"
}
```

### Пошук контенту:
```bash
GET http://localhost:8000/api/content/search?query=Python
```

### Отримання всіх елементів:
```bash
GET http://localhost:8000/api/content/
```

## Технології та принципи

- **Python 3.10+** — мова програмування
- **FastAPI** — сучасний веб-фреймворк з автоматичною документацією
- **Pydantic** — валідація даних та серіалізація
- **Uvicorn** — ASGI сервер для запуску FastAPI
- **Dependency Injection** — через FastAPI `Depends()`
- **Абстракції** — використання ABC для інтерфейсів
- **Bагатошарова архітектура** — розділення Presentation, Business Logic, Data Access
- **SOLID принципи** — зокрема Dependency Inversion та Single Responsibility

## Можливі розширення

1. **Персистентне сховище:** Замінити `InMemoryContentRepository` на реалізацію з базою даних (SQLite, PostgreSQL)
2. **Аутентифікація:** Додати JWT токени для захисту API
3. **Кешування:** Додати Redis для кешування популярних запитів
4. **Валідація бізнес-правил:** Розширити `ContentService` валідацією
5. **Логування:** Додати структуроване логування операцій
6. **Тестування:** Додати unit та integration тести

