import re
from collections import Counter
import pymorphy3
import streamlit as st

morph = pymorphy3.MorphAnalyzer()

STOP_WORDS = [
    "и", "в", "во", "на", "с", "со", "к", "ко", "по", "за", "от", "до", "у", "о", "об",
    "а", "но", "или", "не", "что", "это", "как", "я", "ты", "он", "она", "мы", "вы", "они",
    "же", "ли", "бы", "то", "для", "при", "из", "так", "все", "его", "ее", "их"
]


def split_sentences(text):
    parts = re.split(r'[.!?]+', text)
    sentences = []
    for s in parts:
        if s.strip() != "":
            sentences.append(s.strip())
    return sentences


def clean_words(text, remove_stop=True):
    words = re.findall(r'[а-яА-ЯёЁa-zA-Z-]+', text.lower())
    if not remove_stop:
        return words
    result = []
    for w in words:
        if w not in STOP_WORDS and len(w) > 1:
            result.append(w)
    return result


def normalize_words(words):
    result = []
    for w in words:
        p = morph.parse(w)[0]
        result.append(p.normal_form)
    return result


def analyze_text(text, remove_stop=True, top_n=10):
    sentences = split_sentences(text)
    all_words = clean_words(text, False)
    filtered_words = clean_words(text, remove_stop)
    normal_words = normalize_words(filtered_words)

    char_count = len(text)
    char_no_spaces = len(re.sub(r'\s+', '', text))
    word_count = len(all_words)
    sentence_count = len(sentences)
    reading_time = round(word_count / 180, 1)

    if sentence_count > 0:
        avg_len = round(word_count / sentence_count, 1)
    else:
        avg_len = 0

    if avg_len > 18:
        complexity = "Высокая"
    elif avg_len > 11:
        complexity = "Средняя"
    else:
        complexity = "Лёгкая"

    if len(all_words) > 0:
        longest_word = max(all_words, key=len)
        shortest_word = min(all_words, key=len)
    else:
        longest_word = "-"
        shortest_word = "-"

    if len(normal_words) > 0:
        unique_percent = round(len(set(normal_words)) / len(normal_words) * 100, 1)
    else:
        unique_percent = 0

    top_words = Counter(normal_words).most_common(top_n)

    if remove_stop:
        clean_text = " ".join(filtered_words)
    else:
        clean_text = re.sub(r'\s+', ' ', text).strip()

    tips = []
    if avg_len > 18:
        tips.append("В тексте слишком длинные предложения, лучше разбить их на части.")
    if len(top_words) > 0 and top_words[0][1] >= 4:
        tips.append(f"Слово «{top_words[0][0]}» повторяется {top_words[0][1]} раз, замените часть повторов синонимами.")
    if len(tips) == 0:
        tips.append("Текст читается легко, частых повторов нет.")

    return {
        "char_count": char_count,
        "char_no_spaces": char_no_spaces,
        "word_count": word_count,
        "sentence_count": sentence_count,
        "reading_time": reading_time,
        "complexity": complexity,
        "longest_word": longest_word,
        "shortest_word": shortest_word,
        "unique_percent": unique_percent,
        "top_words": top_words,
        "clean_text": clean_text,
        "tips": tips
    }


st.title("Анализатор текста на Python")

remove_stop = st.sidebar.checkbox("Удалять стоп-слова", value=True)
top_n = st.sidebar.slider("Количество ключевых слов", 5, 20, 10)

uploaded_file = st.file_uploader("Загрузить файл .txt", type=["txt"])
default_text = ""
if uploaded_file is not None:
    default_text = uploaded_file.read().decode("utf-8", errors="ignore")

user_text = st.text_area("Введите текст для проверки:", value=default_text, height=200)

if st.button("Проверить текст"):
    if user_text.strip() == "":
        st.warning("Сначала вставьте текст или загрузите файл.")
    else:
        res = analyze_text(user_text, remove_stop, top_n)

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Символов", res["char_count"])
        c2.metric("Без пробелов", res["char_no_spaces"])
        c3.metric("Слов", res["word_count"])
        c4.metric("Предложений", res["sentence_count"])
        c5.metric("Время чтения", f"{res['reading_time']} мин")

        st.write(f"Сложность текста: {res['complexity']}")
        st.write(f"Уникальность слов: {res['unique_percent']}%")
        st.write(f"Самое длинное слово: {res['longest_word']} | Самое короткое: {res['shortest_word']}")

        st.subheader("Ключевые слова")
        if len(res["top_words"]) > 0:
            chart_dict = {}
            for word, count in res["top_words"]:
                chart_dict[word] = count
            st.bar_chart(chart_dict)

        st.subheader("Рекомендации")
        for tip in res["tips"]:
            st.info(tip)

        st.subheader("Очищенный текст")
        st.text_area("Результат:", value=res["clean_text"], height=150)
