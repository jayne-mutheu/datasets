import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from collections import Counter
from wordcloud import WordCloud


@st.cache_data
def load_data():
    # Load metadata.csv (place it in same folder as this script)
    df = pd.read_csv("metadata.csv")

    # Drop rows missing essential info
    df = df.dropna(subset=["title", "publish_time"])

    # Convert publish_time to datetime
    df["publish_time"] = pd.to_datetime(df["publish_time"], errors="coerce")

    # Extract publication year
    df["year"] = df["publish_time"].dt.year

    # Add abstract word count
    df["abstract_word_count"] = df["abstract"].fillna("").apply(lambda x: len(x.split()))

    return df

df = load_data()

# -------------------------------
# Streamlit App Layout
# -------------------------------
st.set_page_config(page_title="CORD-19 Data Explorer", layout="wide")
st.title("📊 CORD-19 Data Explorer")
st.write("An interactive app to explore COVID-19 research papers (CORD-19 dataset).")

# Sidebar filters
st.sidebar.header("Filters")
year_min = int(df["year"].min())
year_max = int(df["year"].max())
year_range = st.sidebar.slider("Select Year Range", year_min, year_max, (2020, 2021))

# Filter data
filtered = df[(df["year"] >= year_range[0]) & (df["year"] <= year_range[1])]

# -------------------------------
# Analysis & Visualizations
# -------------------------------

# Publications by year
st.subheader("📈 Publications by Year")
year_counts = filtered["year"].value_counts().sort_index()
st.bar_chart(year_counts)

# Top journals
st.subheader("🏛️ Top Journals")
top_journals = filtered["journal"].value_counts().head(10)
st.bar_chart(top_journals)

# Common words in titles
st.subheader("📝 Common Words in Titles")
words = " ".join(filtered["title"].dropna()).lower().split()
common_words = Counter(words).most_common(20)
common_df = pd.DataFrame(common_words, columns=["Word", "Frequency"])
st.dataframe(common_df)

# Word cloud
st.subheader("☁️ Word Cloud of Titles")
text = " ".join(filtered["title"].dropna())
wc = WordCloud(width=800, height=400, background_color="white").generate(text)

fig, ax = plt.subplots(figsize=(10, 5))
ax.imshow(wc, interpolation="bilinear")
ax.axis("off")
st.pyplot(fig)

# Data preview
st.subheader("📄 Sample Data")
st.write(filtered[["title", "journal", "year", "authors"]].head(10))
