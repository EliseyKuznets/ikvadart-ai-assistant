import os
from typing import Dict

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="AI-помощник Иквадарт", page_icon="🤖", layout="wide")

st.title("🤖 Интеллектуальный помощник ООО «Иквадарт»")
st.caption("Учебный прототип для классификации обращений клиентов и подготовки черновиков ответов.")

CATEGORIES = {
    "Ошибка / техническая проблема": ["ошибка", "не работает", "сбой", "баг", "упало", "не запускается"],
    "Новая функция": ["добавить", "новая функция", "возможность", "разработать", "улучшить"],
    "Консультация": ["как", "подскажите", "вопрос", "настроить", "инструкция"],
    "Доступ / аккаунт": ["доступ", "пароль", "аккаунт", "войти", "авторизация"],
}

def classify_locally(message: str) -> str:
    text = message.lower()
    scores: Dict[str, int] = {
        category: sum(1 for word in words if word in text)
        for category, words in CATEGORIES.items()
    }
    best = max(scores, key=scores.get)
    return best if scores[best] else "Требуется уточнение"

def draft_locally(message: str, category: str) -> str:
    return (
        "Здравствуйте! Спасибо за обращение.\n\n"
        f"Мы зарегистрировали ваш запрос в категории «{category}». "
        "Специалист изучит описание и при необходимости уточнит детали.\n\n"
        "Чтобы ускорить обработку, пожалуйста, приложите шаги воспроизведения, "
        "скриншот или текст сообщения об ошибке (если применимо).\n\n"
        "С уважением,\nСлужба поддержки ООО «Иквадарт»"
    )

def analyze_with_openai(message: str):
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            input=[
                {
                    "role": "system",
                    "content": (
                        "Ты помощник IT-компании. Проанализируй обращение клиента. "
                        "Ответь по-русски в формате: Категория; Приоритет (низкий/средний/высокий); "
                        "Краткое резюме; Черновик вежливого ответа; Какие данные нужно уточнить. "
                        "Не выдумывай факты и не обещай сроки."
                    ),
                },
                {"role": "user", "content": message},
            ],
        )
        return response.output_text
    except Exception as exc:
        return f"Не удалось выполнить анализ через API: {exc}"

with st.sidebar:
    st.header("О проекте")
    st.write("Демонстрационный прототип автоматизации первичной обработки клиентских заявок.")
    st.info("Без OPENAI_API_KEY приложение работает в демонстрационном режиме. Все решения нужно проверять сотруднику.")

message = st.text_area(
    "Текст обращения клиента",
    height=180,
    placeholder="Например: После обновления программы не открывается раздел отчётов. Появляется ошибка...",
)

if st.button("Проанализировать обращение", type="primary", disabled=not message.strip()):
    with st.spinner("Анализируем обращение..."):
        api_result = analyze_with_openai(message)
        if api_result:
            st.subheader("Результат ИИ-анализа")
            st.markdown(api_result)
        else:
            category = classify_locally(message)
            st.subheader("Результат классификации")
            st.metric("Предполагаемая категория", category)
            st.text_area("Черновик ответа клиенту", draft_locally(message, category), height=220)
            st.caption("Использован демонстрационный алгоритм по ключевым словам. Для полноценного ИИ добавьте API-ключ.")

st.divider()
st.subheader("Предлагаемый рабочий процесс")
st.markdown(
    "1. Сотрудник получает обращение клиента.\n"
    "2. Помощник предлагает категорию и приоритет.\n"
    "3. ИИ формирует краткое резюме и черновик ответа.\n"
    "4. Сотрудник проверяет результат, при необходимости редактирует и отправляет ответ.\n\n"
    "**Важно:** прототип не подключён к CRM или рабочей почте и не отправляет сообщения автоматически."
)
