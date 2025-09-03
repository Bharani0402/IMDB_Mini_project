
import streamlit as st
import pandas as pd
import mysql.connector
import matplotlib.pyplot as plt
import re
import altair as alt
import seaborn as sns
import numpy as np
import plotly.express as px

# Connect to MySQL
mydb = mysql.connector.connect(
 host="localhost",
 user="root",
 password="",
)

print(mydb)
mycursor = mydb.cursor(buffered=True)
def parse_duration_to_hours(duration_str):
    if not isinstance(duration_str, str) or duration_str.strip() == "":
        return None
    
    duration_str = duration_str.replace(" ", "").lower()
    h_match = re.search(r'(\d+)h', duration_str)
    m_match = re.search(r'(\d+)m', duration_str)

    hours = int(h_match.group(1)) if h_match else 0
    minutes = int(m_match.group(1)) if m_match else 0

    return hours + minutes / 60
def parse_voting(v):
        v = v.strip().lower()
        if 'k' in v:
            return int(float(v.replace('k', '')) * 1000)
        else:
            return int(v)
st.sidebar.title("🎬 IMDb Dashboard")
selected_option = st.sidebar.selectbox(
    "Choose Analysis",
    [
        "Home",
        "Top Rated Movies",                      # 1st
        "Movies by Genre Count",                 # 2nd
        "Average Duration per Genre",            # 3rd
        "Average Vote Count by Genre",           # 4th
        "Ratings Distribution",                  # 5th
        "Top Rated Movie per Genre",             # 6th
        "Total Voting Counts by Genre",          # 7th
        "Shortest & Longest Movies",             # 8th
        "Average Ratings by Genre",              # 9th
        "Ratings vs Voting Scatter"              # 10th
    ]
)
#1st query
if selected_option == "Home":
    st.title("🎥 Welcome to the IMDb Analytics Dashboard")
    st.markdown("""
    This dashboard lets you explore movie data from IMDb using interactive charts and insights.

    **What you can do:**
    - View top-rated movies
    - Analyze genre popularity
    - Explore voting trends
    - Discover duration extremes
    - Visualize rating distributions

    👉 Use the sidebar to select a topic and dive into the data!
    """)
elif selected_option == "Top Rated Movies":
    mycursor.execute("select * from imdb.movies where rating is not null and voting is not null")
    data = mycursor.fetchall()
    df = pd.DataFrame(data, columns=["Title","Genre","Rating","voting","Duration"])
    df['voting']=df['voting'].astype(str)
    df['voting'] = df['voting'].apply(parse_voting)
    top_movies=df.sort_values(by=['Rating','voting'],ascending=False)
    st.title("🎬 Distinct Movie Genres")
    st.dataframe(top_movies[["Title","Genre","Rating","voting","Duration"]].head(10))
 
#2nd Query
# SQL query to count movies by genre
elif selected_option== "Movies by Genre Count":
    query = "SELECT Genre, COUNT(*) as Count FROM imdb.movies GROUP BY Genre"
    mycursor.execute(query)

    # Convert to DataFrame
    data = mycursor.fetchall()
    df = pd.DataFrame(data, columns=["Genre", "Count"])

    # Bar chart
    st.title("Movies by Genre")
    st.bar_chart(df.set_index("Genre"))
#third Query#
elif selected_option== "Average Duration per Genre":
    mycursor.execute("SELECT genre, duration FROM imdb.movies")
    data = mycursor.fetchall()
    df = pd.DataFrame(data, columns=["Genre", "Duration"])

    # --- Convert duration ---
    df['Duration_Hours'] = df['Duration'].apply(parse_duration_to_hours)

    #changing null values

    #df_clean = df.dropna(subset=['Duration_Hours'])
    # --- Group by genre and calculate average ---
    avg_duration = df.groupby('Genre')['Duration_Hours'].mean().reset_index()
    avg_duration['Avg_Duration_Hours'] = avg_duration['Duration_Hours'].round(2)

    # --- Plot horizontal bar chart ---
    st.title("🎥 Average Movie Duration per Genre")

    chart = alt.Chart(avg_duration).mark_bar(size=30).encode(
        y=alt.Y('Genre:N', sort='-x', title="Genre"),
        x=alt.X('Avg_Duration_Hours:Q', title="Average Duration (Hours)"),
        tooltip=['Genre', 'Avg_Duration_Hours']
    ).properties(
        width=600,
        height=400
    )

    st.altair_chart(chart, use_container_width=True)

#fourth query
elif selected_option== "Average Vote Count by Genre":
    mycursor.execute("SELECT genre,voting FROM imdb.movies where voting is not null")
    data = mycursor.fetchall()
    df = pd.DataFrame(data, columns=['genre', 'voting'])
    df['voting'] = df['voting'].astype(str)
    df['voting'] = df['voting'].apply(parse_voting)
    avg_voting = df.groupby('genre')['voting'].mean().reset_index()
    avg_voting['Avg_Voting'] = avg_voting['voting'].round(2)
    st.title("Average Vote Count by Genre 🎬")
    # st.write("This chart shows how voting counts vary across different movie genres, based on live database query.")

    # Plotting
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(x='genre', y='Avg_Voting', data=avg_voting, palette='mako', ax=ax)
    ax.set_title('Average Vote Count by Genre')
    ax.set_xlabel('Average Vote Count')
    ax.set_ylabel('Genre')
    st.pyplot(fig)
#fifth
elif selected_option== "Ratings Distribution":
    mycursor.execute("SELECT rating FROM imdb.movies WHERE rating IS NOT NULL")
    data = mycursor.fetchall()

    # Convert to DataFrame
    df = pd.DataFrame(data, columns=['rating'])

    # Streamlit UI
    st.subheader("📊 Histogram of Ratings")
    fig1, ax1 = plt.subplots()
    sns.histplot(df['rating'], bins=25, kde=True, color='skyblue', ax=ax1)
    ax1.set_xlabel("Rating")
    ax1.set_ylabel("Frequency")
    st.pyplot(fig1)
#6th query
elif selected_option== "Top Rated Movie per Genre":
    mycursor.execute("SELECT genre, title, rating FROM imdb.movies m1 WHERE rating = ( SELECT MAX(rating) FROM imdb.movies m2 WHERE m2.genre = m1.genre)ORDER BY genre;")
    data = mycursor.fetchall()

    # Convert to DataFrame
    df = pd.DataFrame(data, columns=['genre','title','rating'])

    st.title('🎞 Top rated movies based on genre')
    st.dataframe(df)
#7th
elif selected_option== "Total Voting Counts by Genre":
    mycursor.execute("SELECT genre, (voting) FROM imdb.movies where voting is not null")
    data = mycursor.fetchall()
    df = pd.DataFrame(data, columns=['genre','voting'])
    df['voting']=df['voting'].astype(str)
    df['voting'] = df['voting'].apply(parse_voting)
    genre_votes = df.groupby('genre')['voting'].sum().sort_values(ascending=False)
    st.title("🎬 Total Voting Counts by Genre")
    fig, ax = plt.subplots()
    ax.pie(genre_votes, labels=genre_votes.index, autopct='%1.1f%%', startangle=90)
    ax.axis('equal')
    st.pyplot(fig)
#8th
elif selected_option== "Shortest & Longest Movies":
    mycursor.execute("SELECT * FROM imdb.movies where duration is not null")
    data = mycursor.fetchall()
    df = pd.DataFrame(data, columns=["Title","Genre","Rating","Voting","duration"])
    df = pd.DataFrame(data, columns=["Title", "Genre", "Rating", "Voting", "Duration"])

    # Step 1: Filter valid duration strings (e.g., "2h 15m", "135m")
    def is_valid_duration(duration):
        if isinstance(duration, str):
            duration = duration.lower()
            return bool(re.search(r'\d+h|\d+m', duration))
        return False

    df = df[df['Duration'].apply(is_valid_duration)]
    #parse
   
    df['Duration_Hours'] = df['Duration'].apply(parse_duration_to_hours)

    # Step 3: Drop rows where parsing failed
    # df = df.dropna(subset=['Duration_Hours'])

    # Step 4: Find shortest and longest movies
    shortest = df[df['Duration_Hours'] == df['Duration_Hours'].min()]
    longest = df[df['Duration_Hours'] == df['Duration_Hours'].max()]

    # Step 5: Display in Streamlit
    st.title("🎬 Shortest & Longest Movies")

    st.subheader("🕒 Shortest Movie")
    st.table(shortest[["Title", "Genre", "Rating", "Voting", "Duration"]])

    st.subheader("⏳ Longest Movie")
    st.table(longest[["Title", "Genre", "Rating", "Voting", "Duration"]])

#9thquery
elif selected_option== "Average Ratings by Genre":
    mycursor.execute("SELECT genre,avg(rating) FROM imdb.movies where rating is not null group by genre")
    data = mycursor.fetchall()
    df = pd.DataFrame(data, columns=['genre','voting'])
    # df['genre'] = df['genre'].astype(str)
    st.title("🎬 Average Ratings by Genre Heatmap")
    df['group'] = np.where(df['voting'] >= 6.3, 'High', 
                    np.where(df['voting'] >= 6.1, 'Medium', 'Low'))

    # Pivot into a heatmap-friendly shape: genres as rows, groupings as columns
    heatmap_df = df.pivot_table(index='genre', columns='group', values='voting')

    # Plot heatmap
    fig, ax = plt.subplots(figsize=(8, len(heatmap_df) * 0.6))
    sns.heatmap(heatmap_df, annot=True, cmap="coolwarm", fmt=".2f", linewidths=0.5, ax=ax)

    ax.set_title("🎬 IMDb Average Ratings by Genre (Grouped View)")
    st.pyplot(fig)
#10th
elif selected_option== "Ratings vs Voting Scatter":
    mycursor.execute("SELECT rating,voting FROM imdb.movies where rating is not null and voting is not null")
    data = mycursor.fetchall()
    df = pd.DataFrame(data, columns=['rating','voting'])
    df['voting']=df['voting'].astype(str)
    def parse_voting(v):
        v = v.strip().lower()
        if 'k' in v:
            return int(float(v.replace('k', '')) * 1000)
        else:
            return int(v)
    df['voting'] = df['voting'].apply(parse_voting)
    st.title("🎯 Relationship Between Ratings and Voting Counts")

    fig, ax = plt.subplots()
    ax.scatter(df['rating'], df['voting'], alpha=0.6, color='teal')
    ax.set_xlabel("Rating")
    ax.set_ylabel("Voting Count")
    ax.set_title("Relationship Between Ratings and Voting Counts")
    st.pyplot(fig)
else:
    st.write("*Thankyou")


mycursor.execute("SELECT * FROM imdb.movies where duration is not null and rating is not null and voting is not null")
data = mycursor.fetchall()
df = pd.DataFrame(data, columns=["Title","Genre","Rating","Voting","duration"])

# --- Duration & Voting Parsing ---
def parse_duration_to_hours(duration):
    if not isinstance(duration, str) or duration.strip() == "":
        return None
    duration = duration.replace(" ", "").lower()
    h_match = re.search(r'(\d+)h', duration)
    m_match = re.search(r'(\d+)m', duration)
    hours = int(h_match.group(1)) if h_match else 0
    minutes = int(m_match.group(1)) if m_match else 0
    return hours + minutes / 60

def parse_voting(v):
    v = v.strip().lower()
    if 'k' in v:
        return int(float(v.replace('k', '')) * 1000)
    else:
        return int(v)

# --- Apply Parsing ---
df['Duration_Hours'] = df['duration'].apply(parse_duration_to_hours)
df['Duration_Hours'] = df['Duration_Hours'].round(1)
df['Voting'] = df['Voting'].astype(str).apply(parse_voting)

# --- Sidebar Main Filter Category ---
st.sidebar.title("🎬 Filter by Category")
filter_category = st.sidebar.radio("Choose Filter Type", ["Duration (Hrs)", "Ratings", "Voting Counts", "Genre"])

# --- Filtering Logic ---
filtered_df = df.copy()

if filter_category == "Duration (Hrs)":
    duration_option = st.sidebar.radio("Select Duration Range", ["All", "< 2 hrs", "2–3 hrs", "> 3 hrs"])
    if duration_option == "< 2 hrs":
        filtered_df = filtered_df[filtered_df['Duration_Hours'] < 2]
    elif duration_option == "2–3 hrs":
        filtered_df = filtered_df[(filtered_df['Duration_Hours'] >= 2) & (filtered_df['Duration_Hours'] <= 3)]
    elif duration_option == "> 3 hrs":
        filtered_df = filtered_df[filtered_df['Duration_Hours'] > 3]

elif filter_category == "Ratings":
    rating_option = st.sidebar.radio("Select Rating Range", ["> 9.0", "8.0 – 9.0", "7.0 – 8.0", "< 7.0"])
    if rating_option == "> 9.0":
        filtered_df = filtered_df[filtered_df['Rating'] > 9.0]
    elif rating_option == "8.0 – 9.0":
        filtered_df = filtered_df[(filtered_df['Rating'] >= 8.0) & (filtered_df['Rating'] <= 9.0)]
    elif rating_option == "7.0 – 8.0":
        filtered_df = filtered_df[(filtered_df['Rating'] >= 7.0) & (filtered_df['Rating'] < 8.0)]
    elif rating_option == "< 7.0":
        filtered_df = filtered_df[filtered_df['Rating'] < 7.0]

elif filter_category == "Voting Counts":
    vote_option = st.sidebar.radio("Select Vote Range", ["> 100k", "50k – 100k", "10k – 50k", "< 10k"])
    if vote_option == "> 100k":
        filtered_df = filtered_df[filtered_df['Voting'] > 100000]
    elif vote_option == "50k – 100k":
        filtered_df = filtered_df[(filtered_df['Voting'] >= 50000) & (filtered_df['Voting'] <= 100000)]
    elif vote_option == "10k – 50k":
        filtered_df = filtered_df[(filtered_df['Voting'] >= 10000) & (filtered_df['Voting'] < 50000)]
    elif vote_option == "< 10k":
        filtered_df = filtered_df[filtered_df['Voting'] < 10000]

elif filter_category == "Genre":
    genre_option = st.sidebar.radio("Select Genre", sorted(df['Genre'].dropna().unique()))
    filtered_df = filtered_df[filtered_df['Genre'] == genre_option]

# --- Display Results ---
st.title("🎥 Filtered Movie Results")
st.dataframe(filtered_df[["Title", "Genre", "Rating", "Voting", "duration", "Duration_Hours"]])


##Third scenario
# Sidebar filters
st.sidebar.title("🎬 Movie Filters")

# Genre selection
genre_list = pd.read_sql("SELECT DISTINCT genre FROM imdb.movies ORDER BY genre", mydb)['genre'].tolist()
selected_genre = st.sidebar.selectbox("Select Genre", genre_list)
# Whole number sliders for duration range
min_duration = st.sidebar.slider("Minimum Duration (hrs)", 0, 5, 2, step=1)
max_duration = st.sidebar.slider("Maximum Duration (hrs)", 0, 5, 3, step=1)
# Other filters
min_rating = st.sidebar.slider("Minimum Rating", 0.0, 10.0, 8.0,step=1.0)
min_votes = st.sidebar.number_input("Minimum Vote Count", value=50000, step=10000)
# SQL query (duration stored as raw string, so we fetch and parse in Python)
query = f"""
SELECT genre, title, rating, duration, voting
FROM imdb.movies
WHERE genre = '{selected_genre}'
  AND rating > {min_rating}
ORDER BY rating DESC
"""

# Fetch raw data
df = pd.read_sql(query, mydb)

# Apply parser and filter by duration range
df['duration'] = df['duration'].apply(parse_duration_to_hours)
df['voting'] = df['voting'].apply(parse_voting)
filtered_df = df[
    (df['duration'] >= min_duration) &
    (df['duration'] <= max_duration) &
    (df['voting'] > min_votes)
]

# Display results
st.title(f"🎥 Filtered Movies: {selected_genre}")
st.dataframe(filtered_df)