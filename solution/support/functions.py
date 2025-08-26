from io import StringIO

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.animation import FuncAnimation
import requests
import plotly.express as px
from collections import Counter
import networkx as nx

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette('Set2')
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 12

def plot_global_movie_production_by_country(movies_df, countries_df):
    """
        Creates a pie chart showing global movie production by country, highlighting the top 10 countries
        and grouping others into 'Others'.

        Parameters:
            movies_df (pd.DataFrame): DataFrame containing movie data.
            countries_df (pd.DataFrame): DataFrame containing country data.
        """
    # Unisci i dati per associare ogni film al suo paese
    movies_countries = pd.merge(movies_df, countries_df, on='id')
    # Conta il numero di film prodotti per paese
    country_production = movies_countries['country'].value_counts().reset_index()
    country_production.columns = ['country', 'count']

    # Ordina e seleziona i primi 10 paesi
    top_countries = country_production.head(10).copy()
    others_count = country_production.iloc[10:]['count'].sum()
    # Aggiungi la categoria 'Others'
    others_row = pd.DataFrame({'country': ['Others'], 'count': [others_count]})
    top_countries = pd.concat([top_countries, others_row], ignore_index=True)

    # Calcola le percentuali
    total_movies = top_countries['count'].sum()
    top_countries['percentage'] = (top_countries['count'] / total_movies * 100).round(1)

    # Crea il grafico a torta
    plt.figure(figsize=(14, 10))
    wedges, texts, autotexts = plt.pie(
        top_countries['count'],
        labels=top_countries['country'],
        autopct='%1.1f%%',
        startangle=90,
        explode=[0.1 if i == 0 else 0 for i in range(len(top_countries))],
        shadow=True,
        textprops={'fontsize': 12}
    )

    legend_labels = [f"{country} ({count:,} film, {pct}%)"
                     for country, count, pct in zip(
            top_countries['country'],
            top_countries['count'],
            top_countries['percentage']
        )]

    plt.legend(
        wedges,
        legend_labels,
        title=f"Countries (Total: {total_movies:,} films)",
        loc="center left",
        bbox_to_anchor=(1, 0, 0.5, 1)
    )

    plt.title('Global Cinematographic Production by Country', fontsize=18)
    plt.axis('equal')
    plt.tight_layout()
    plt.show()

def total_global_productions_plot(yearly_productions):
    """
        Plots a bar chart showing the total global movie production numbers for Eastern, Western, and Other categories.

        Parameters:
            yearly_productions (pd.DataFrame): DataFrame with production counts by category.
        """
    total_eastern = yearly_productions['Eastern'].sum()
    total_western = yearly_productions['Western'].sum()
    total_other=yearly_productions['Other'].sum()

    # Create a bar chart visualization
    plt.figure(figsize=(10, 8))
    bars = plt.bar(['Other','Eastern', 'Western'],
                   [total_other,total_eastern, total_western],
                   color=['#ff7f0e', '#1f77b4', '#2ca02c'])

    # Add value labels on top of bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2., height + 5,
                 f'{int(height):,}',
                 ha='center', va='bottom', fontsize=12)

    plt.title('Total Global Movie Production Numbers', fontsize=16)
    plt.ylabel('Number of Movies', fontsize=14)
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.show()

def global_cinematographic_production_plot(country_production):
    """
        Creates a pie chart showing global cinematographic production by country, highlighting the top 10 countries.

        Parameters:
            country_production (pd.DataFrame): DataFrame with production counts by country.
        """
    #country_production = production_data.groupby('country').size().reset_index(name='count')

    # Sort by movie count in descending order
    country_production = country_production.sort_values('count', ascending=False)

    # Get top countries for better visualization (top 10 countries + "Others")
    top_countries = country_production.head(10).copy()
    others_count = country_production.iloc[10:]['count'].sum()

    # Add an "Others" category for all countries beyond top 10
    others_row = pd.DataFrame({'country': ['Others'], 'count': [others_count]})
    top_countries = pd.concat([top_countries, others_row], ignore_index=True)

    # Calculate percentages
    total_movies = top_countries['count'].sum()
    top_countries['percentage'] = (top_countries['count'] / total_movies * 100).round(1)

    # Create a pie chart
    plt.figure(figsize=(14, 10))
    wedges, texts, autotexts = plt.pie(
        top_countries['count'],
        labels=top_countries['country'],
        autopct='%1.1f%%',
        startangle=90,
        explode=[0.1 if i == 0 else 0 for i in range(len(top_countries))],  # Explode the largest slice
        shadow=True,
        textprops={'fontsize': 12}
    )

    # Enhance the legend to include actual counts
    legend_labels = [f"{country} ({count:,} movies, {pct}%)"
                     for country, count, pct in zip(
            top_countries['country'],
            top_countries['count'],
            top_countries['percentage']
        )]

    plt.legend(wedges, legend_labels, title="Countries",
               loc="center left",
               bbox_to_anchor=(1, 0, 0.5, 1))

    plt.title('Global Cinematographic Production by Country', fontsize=18)
    plt.axis('equal')
    plt.tight_layout()
    plt.show()

def american_film_production_plot(yearly):
    """
        Plots the number of American films produced over time.

        Parameters:
            yearly (pd.DataFrame): DataFrame with yearly production counts.
        """
    # Plot
    plt.figure(figsize=(12, 8))
    plt.plot(yearly['year_release'], yearly['count'], marker='o')
    plt.title('American Film Production Over Time')
    plt.xlabel('Year')
    plt.ylabel('Number of Films Produced')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

def most_important_genres_over_the_time_america_plot(us_films_genres):
    """
        Creates an animated bar chart showing the most important genres in American films over time.

        Parameters:
            us_films_genres (pd.DataFrame): DataFrame containing American films and their genres.
        """
    us_films_genres = us_films_genres.dropna(subset=['year_release', 'genre'])
    us_films_genres = us_films_genres[us_films_genres['year_release'].astype(str).str.isnumeric()]
    us_films_genres['year_release'] = us_films_genres['year_release'].astype(int)
    us_films_genres = us_films_genres[(us_films_genres['year_release'] >= 1900) & (us_films_genres['year_release'] <= 2023)]
    decades = sorted(set(us_films_genres['year_release'] // 10 * 10))

    # Trova i top 10 generi complessivi
    top_genres = us_films_genres['genre'].value_counts().index.tolist()

    # Ordine fisso dei generi
    genre_order = top_genres

    # Palette fissa
    palette = dict(zip(genre_order, sns.color_palette("Set2", len(genre_order))))

    fig, ax = plt.subplots(figsize=(12, 8))

    def update(decade):
        ax.clear()

        # Dati per la decade corrente
        decade_data = us_films_genres[
            (us_films_genres['year_release'] >= decade) &
            (us_films_genres['year_release'] < decade + 10)
            ]['genre'].value_counts()

        # Assicurati che tutti i generi siano presenti (anche se con 0)
        decade_data = decade_data.reindex(genre_order, fill_value=0)

        # Plot con ordine e colori fissi
        sns.barplot(
            x=decade_data.values,
            y=decade_data.index,
            ax=ax,
            order=genre_order,
            palette=palette
        )

        ax.set_title(f' Most important genres({int(decade)}-{int(decade+9)})')
        ax.set_xlabel('Number of productions')
        ax.set_ylabel('Genres')
        ax.grid(True, axis='x', alpha=0.3)
        plt.tight_layout()

    ani = FuncAnimation(fig, update, frames=decades, interval=2000, blit=False, repeat=True)
    plt.close(fig)  # Prevents the static plot from showing
    return ani

def fetch_historical_events(start_year=1900, end_year=2023, api_key=None, country_filter=None):
    """
    Fetches historical events for the given year range using API Ninjas.

    Parameters:
        start_year (int): First year to fetch.
        end_year (int): Last year to fetch.
        api_key (str): Your API Ninjas key.
        country_filter (str): Optional country keyword filter for events.

    Returns:
        pd.DataFrame: DataFrame with year, event, description.
    """
    if api_key is None:
        raise ValueError("Please provide your API Ninjas API key.")

    url = "https://api.api-ninjas.com/v1/historicalevents"
    headers = {'X-Api-Key': api_key}
    events = []

    for year in range(start_year, end_year + 1):
        params = {'year': year}
        resp = requests.get(url, headers=headers, params=params)
        if resp.status_code == 200:
            data = resp.json()
            for ev in data:
                if not country_filter or (country_filter.lower() in ev['event'].lower()):
                    events.append({
                        'year': year,
                        'event': ev['event'],
                        'description': ev.get('description', '')
                    })
        else:
            print(f"Failed to fetch for {year}: {resp.status_code}")

    return pd.DataFrame(events)


def plot_genre_trends_with_periods(us_films_genres, historical_periods_df, top_n_genres=5):
    """
    Plots yearly genre trends and overlays historical periods.

    Parameters:
        us_films_genres (pd.DataFrame): DataFrame with film genres.
        historical_periods_df (pd.DataFrame): DataFrame with historical periods.
        top_n_genres (int): Number of top genres to plot.
    """
    us_films_genres = us_films_genres[
        (us_films_genres['year_release'] >= 1900) &
        (us_films_genres['year_release'] <= 2023)
        ]

    df = us_films_genres.dropna(subset=['year_release', 'genre']).copy()
    df = df[df['year_release'].astype(str).str.isnumeric()]
    df['year_release'] = df['year_release'].astype(int)

    genre_counts_by_year = (
        df.groupby(['year_release', 'genre'])
        .size()
        .reset_index(name='count')
    )

    # Scegli i generi da plottare (puoi personalizzare qui)
    top_genres = genre_counts_by_year.groupby('genre')['count'].sum().nlargest(top_n_genres).index
    # top_genres = ["Western","War","Animation","Comedy", "Horror", "Drama"]

    fig, ax = plt.subplots(figsize=(15, 8))

    for genre in top_genres:
        subset = genre_counts_by_year[genre_counts_by_year['genre'] == genre]
        ax.plot(subset['year_release'], subset['count'], label=genre)

    # Alterna la posizione delle etichette per evitare sovrapposizioni
    ylim = ax.get_ylim()
    for i, (_, row) in enumerate(historical_periods_df.iterrows()):
        ax.axvspan(row['start_year'], row['end_year'], color='gray', alpha=0.15)
        mid_point = (row['start_year'] + row['end_year']) / 2
        y_pos = ylim[1] * (0.93 if i % 2 == 0 else 0.80)
        ax.text(
            mid_point, y_pos, row['event_name'],
            ha='center', va='top', fontsize=9, rotation=90, alpha=0.8,
            bbox=dict(facecolor='white', alpha=0.7, edgecolor='none', boxstyle='round,pad=0.2')
        )

    ax.set_title("US Film Genre Trends with Historical Periods", fontsize=16)
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of Productions")
    ax.legend(title="Genres")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

def plot_theme_trends_with_periods(us_films_themes, historical_periods_df, top_n_themes=6):
    """
    Plots yearly theme trends and overlays shaded historical periods.
    Parameters:
        us_films_themes (pd.DataFrame): DataFrame with ['year_release', 'theme'].
        historical_periods_df (pd.DataFrame): DataFrame with ['start_year', 'end_year', 'event_name', 'category'].
        top_n_themes (int): Number of top themes to plot.
    """

    us_films_themes = us_films_themes[
        (us_films_themes['year_release'] >= 1900) &
        (us_films_themes['year_release'] <= 2023)
        ]

    # Clean & prepare data
    df = us_films_themes.dropna(subset=['year_release', 'theme']).copy()
    df = df[df['year_release'].astype(str).str.isnumeric()]
    df['year_release'] = df['year_release'].astype(int)

    theme_counts_by_year = (
        df.groupby(['year_release', 'theme'])
        .size()
        .reset_index(name='count')
    )

    top_themes = theme_counts_by_year.groupby('theme')['count'].sum().nlargest(top_n_themes).index

    fig, ax = plt.subplots(figsize=(15, 8))

    # Plot each top theme
    for theme in top_themes:
        subset = theme_counts_by_year[theme_counts_by_year['theme'] == theme]
        ax.plot(subset['year_release'], subset['count'], label=theme)

    # Shade historical periods
    for _, row in historical_periods_df.iterrows():
        ax.axvspan(row['start_year'], row['end_year'],
                   color='gray', alpha=0.15)  # transparent shading
        mid_point = (row['start_year'] + row['end_year']) / 2
        ax.text(mid_point, ax.get_ylim()[1] * 0.9, row['event_name'],
                ha='center', va='top', fontsize=8, rotation=90, alpha=0.7)

    # Labels & style
    ax.set_title("US Film Theme Trends with Historical Periods", fontsize=16)
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of Productions")
    ax.legend(title="Themes")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

def plot_us_films_world_distribution(us_films, releases_df):
    """
    Displays an interactive map of countries (excluding the USA) where American films have been distributed.
    Parameters:
        us_films (pd.DataFrame): DataFrame of films produced in the USA (must contain at least 'id').
        releases_df (pd.DataFrame): DataFrame with release information (must contain 'id' and 'country').
"""
    # Unisci i film USA con le release per ottenere i paesi di distribuzione
    us_releases = pd.merge(us_films[['id']], releases_df, on='id')

    # Conta il numero di film americani rilasciati per paese
    release_counts = us_releases['country'].value_counts().reset_index()
    release_counts.columns = ['country', 'us_films_released']

    # Escludi gli USA dalla mappa
    release_counts = release_counts[release_counts['country'] != 'USA']

    # Mappa coropletica
    fig = px.choropleth(
        release_counts,
        locations='country',
        locationmode='country names',
        color='us_films_released',
        color_continuous_scale='Viridis',
        title='  Worldwide distribution of films produced in America (excluding the USA)',
        labels={'us_films_released': 'US films distributed'},
        width=1200,
        height=700
    )
    fig.update_geos(showcoastlines=True, showland=True, fitbounds="locations")
    fig.update_layout(coloraxis_colorbar=dict(title="US films distributed", len=0.75, thickness=25))
    fig.show()


def plot_us_films_world_distribution_animated(us_films, releases_df):
    """
    Displays an animated map of countries (excluding the USA) where American films have been distributed, by decade.

    Parameters:
        us_films (pd.DataFrame): DataFrame containing American films (must include 'id' and 'year_release').
        releases_df (pd.DataFrame): DataFrame containing release information (must include 'id' and 'country').
    """
    us_releases = pd.merge(us_films[['id', 'year_release']], releases_df, on='id')
    us_releases = us_releases[us_releases['country'] != 'USA']
    us_releases = us_releases.dropna(subset=['year_release'])
    us_releases['decade'] = (us_releases['year_release'] // 10) * 10

    release_counts = (
        us_releases.groupby(['decade', 'country'])
        .size()
        .reset_index(name='us_films_released')
    )

    fig = px.choropleth(
        release_counts,
        locations='country',
        locationmode='country names',
        color='us_films_released',
        animation_frame='decade',
        color_continuous_scale='Viridis',
        title='Evolution of the worldwide distribution of US films by decade (excluding the USA)',
        labels={'us_films_released': 'US films distributed'},
        width=1200,
        height=700
    )
    fig.update_geos(showcoastlines=True, showland=True, fitbounds="locations")
    fig.update_layout(
        coloraxis_colorbar=dict(title="US films distributed", len=0.75, thickness=25),
        updatemenus=[{
            "type": "buttons",
            "direction": "left",
            "pad": {"r": 10, "t": 87},
            "showactive": False,
            "x": 0.1,
            "xanchor": "right",
            "y": 0,
            "yanchor": "top",
            "buttons": [
                {
                    "args": [None, {"frame": {"duration": 2000, "redraw": True}, "fromcurrent": True, "transition": {"duration": 500}, "mode": "immediate", "loop": True}],
                    "label": "Play",
                    "method": "animate"
                },
                {
                    "args": [[None], {"frame": {"duration": 0, "redraw": False}, "mode": "immediate", "transition": {"duration": 0}}],
                    "label": "Pause",
                    "method": "animate"
                }
            ]
        }]
    )
    fig.show()

def plot_top_languages_trend_for_us_films(movies_countries, languages_df, top_n=10):
    """
    Plots the trend of the top languages (excluding English) in which American films were translated.

    Parameters:
        movies_countries (pd.DataFrame): DataFrame with movie-country associations.
        languages_df (pd.DataFrame): DataFrame with language data.
        top_n (int): Number of top languages to plot.
    """
    # Unisci film USA con lingue e anni
    us_films = movies_countries[movies_countries['country'] == 'USA'][['id', 'year_release']]
    us_languages = pd.merge(us_films, languages_df, on='id')
    us_languages = us_languages[us_languages['language'].str.lower() != 'english']
    us_languages = us_languages.dropna(subset=['year_release'])
    us_languages['year_release'] = us_languages['year_release'].astype(int)
    us_languages = us_languages[(us_languages['year_release'] >= 1930) & (us_languages['year_release'] <= 2023)]
    us_languages['decade'] = (us_languages['year_release'] // 10) * 10

    # Trova le top N lingue complessive
    top_langs = us_languages['language'].value_counts().head(top_n).index.tolist()
    df_top = us_languages[us_languages['language'].isin(top_langs)]

    # Conta per decade e lingua
    trend = df_top.groupby(['decade', 'language']).size().reset_index(name='count')
    trend_pivot = trend.pivot(index='decade', columns='language', values='count').fillna(0)

    # Palette colori ben distinguibile
    colors = plt.get_cmap('tab10').colors
    color_map = {lang: colors[i % len(colors)] for i, lang in enumerate(trend_pivot.columns)}

    plt.figure(figsize=(12, 8))
    for i, lang in enumerate(trend_pivot.columns):
        plt.plot(trend_pivot.index, trend_pivot[lang], marker='o', label=lang, color=color_map[lang], linewidth=2)
    plt.title(f"Trends of top {top_n} languages (excluding English) into which American films are translated by decade")
    plt.xlabel("Decade")
    plt.ylabel("Numbers of films")
    plt.legend(title="Lingua")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

# Esempio di utilizzo della funzione animated_country_production_race
#
# Country production is a very important factor in the cinematographic industry, as it can influence the themes, styles, and narratives of films. The United States has been a dominant force in global cinema for decades, producing a wide range of films that have had a significant impact on both domestic and international audiences.
# ani1 = animated_country_production_race(movies_countries)
# ani1.event_source.start()
def animated_country_production_race(movies_countries, start_year=1920, end_year=2023, top_n=10):
    """
    Creates an animated bar chart showing the race between countries in film production over time.

    Parameters:
        movies_countries (pd.DataFrame): DataFrame with movie-country associations.
        start_year (int): Start year.
        end_year (int): End year.
        top_n (int): Number of top countries to display.
    """
    # Preparazione dati
    df = movies_countries[(movies_countries['year_release'] >= start_year) &
                          (movies_countries['year_release'] <= end_year)].copy()

    # Conta cumulative per paese per anno
    yearly_totals = []
    for year in range(start_year, end_year + 1):
        year_data = df[df['year_release'] <= year]
        country_counts = year_data.groupby('country').size().reset_index(name='count')
        country_counts['year'] = year
        yearly_totals.append(country_counts)

    all_data = pd.concat(yearly_totals, ignore_index=True)

    # Trova i top paesi
    top_countries = df.groupby('country').size().nlargest(top_n).index.tolist()

    fig, ax = plt.subplots(figsize=(14, 8))
    colors = [plt.cm.Set3(i / len(top_countries)) for i in range(len(top_countries))]

    def update(year):
        ax.clear()

        year_data = all_data[all_data['year'] == year]
        year_data = year_data[year_data['country'].isin(top_countries)]
        year_data = year_data.sort_values('count', ascending=True)

        bars = ax.barh(year_data['country'], year_data['count'],
                       color=[colors[top_countries.index(c)] for c in year_data['country']])

        # Aggiungi valori alle barre
        for i, (country, count) in enumerate(zip(year_data['country'], year_data['count'])):
            ax.text(count + max(year_data['count']) * 0.01, i, f'{count:,}',
                    va='center', fontsize=10)

        ax.set_title(f'Cumulative Film Production by Country - {year}', fontsize=16)
        ax.set_xlabel('Total Number of Films Produced')
        ax.set_xlim(0, max(year_data['count']) * 1.15)

    years = list(range(start_year, end_year + 1, 2))  # ogni 2 anni per velocità
    ani = FuncAnimation(fig, update, frames=years, interval=200, repeat=True)

    return ani

#scatter plot of average review scores vs film production along the years
def lineplot_score_by_year(rotten_tomatoes_df, us_films):
    """
        Plots a line chart comparing average review scores and film production over time.

        Parameters:
            rotten_tomatoes_df (pd.DataFrame): DataFrame with Rotten Tomatoes data.
            us_films (pd.DataFrame): DataFrame with American films.
    """
    # Merge the dataframes
    merged_df = pd.merge(rotten_tomatoes_df, us_films, on='movie_title')

    # Create year groups (5-year intervals)
    merged_df['year_group'] = (merged_df['year_release'] // 5) * 5

    # Calculate metrics by year group
    metrics_by_year = merged_df.groupby('year_group').agg({
        'review_score': 'mean',
        'id': 'count'
    }).reset_index()

    metrics_by_year.columns = ['year_group', 'avg_score', 'film_count']

    # Create figure with two y-axes
    fig, ax1 = plt.subplots(figsize=(12, 8))
    ax2 = ax1.twinx()

    # Plot average scores (left y-axis)
    line1 = ax1.plot(metrics_by_year['year_group'], metrics_by_year['avg_score'],
                     color='blue', marker='o', label='Average Score')
    ax1.set_xlabel('Year Group')
    ax1.set_ylabel('Average Review Score', color='blue')
    ax1.tick_params(axis='y', labelcolor='blue')

    # Plot film counts (right y-axis)
    line2 = ax2.plot(metrics_by_year['year_group'], metrics_by_year['film_count'],
                     color='red', marker='s', label='Number of Films', linestyle='--')
    ax2.set_ylabel('Number of Films', color='red')
    ax2.tick_params(axis='y', labelcolor='red')

    # Combine legends
    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    plt.legend(lines, labels, loc='upper left')

    plt.title('Average Review Scores vs. Film Production by 5-Year Periods')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

#HEATMAP OF AVERAGE REVIEW SCORES BY GENRE AND YEAR GROUP
def rotten_tomatoes_american_films(rotten_tomatoes_df, us_films):
    """
        Creates a heatmap of average review scores by genre and year group.

        Parameters:
            rotten_tomatoes_df (pd.DataFrame): DataFrame with Rotten Tomatoes data.
            us_films (pd.DataFrame): DataFrame with American films.
        """

    # Merge the dataframes
    us_rotten_reviews = pd.merge(rotten_tomatoes_df, us_films, on='movie_title')
    # repleace year_release value in intervalling it every 3 years
    us_rotten_reviews['year_group'] = (us_rotten_reviews['year_release'] // 10) * 10

    # Group data by year_group and genre, calculating mean review score
    pivot_data = us_rotten_reviews.pivot_table(
        values='review_score',
        index='genre',
        columns='year_group',
        aggfunc='mean'
    )

    # Create the heatmap
    plt.figure(figsize=(12, 8))
    sns.heatmap(
        pivot_data,
        cmap="YlGnBu",
        fmt=".1f",
        annot=True,  # Show values in cells
        cbar_kws={'label': 'Average Review Score'},
    )

    plt.title('Average Review Scores by Genre and Year Group')
    plt.xlabel('Year Group')
    plt.ylabel('Genre')
    plt.tight_layout()
    plt.show()

# HEATMAP OF PRODUCTIONS BY GENRE AND YEAR
def productions_by_genre_and_year(us_films_genres):
    """
        Creates a heatmap showing the number of productions by genre and year.

        Parameters:
            us_films_genres (pd.DataFrame): DataFrame with American films and their genres.
        """
    us_films_genres['year_group'] = (us_films_genres['year_release'] // 10) * 10

    pivot_data = us_films_genres.pivot_table(
        values='id',
        index='genre',
        columns='year_group',
        aggfunc='count',
        fill_value=0
    )
    # Create the heatmap
    plt.figure(figsize=(12, 8))
    sns.heatmap(
        pivot_data,
        cmap="YlGnBu",
        fmt="d",
        annot=True,  # Show values in cells
        cbar_kws={'label': 'Number of Productions'},
    )
    plt.title('Count of Productions by Genre and Year Group')
    plt.xlabel('Year Group')
    plt.ylabel('Genre')
    plt.tight_layout()
    plt.show()

#plot that displays the top 10 studios by number of films produced in the US, with a bar chart showing the number of films produced by each studio.
def top_studios_by_films(us_films, studios_df, top_n=10):
    """
        Displays the top studios by the number of films produced in the US.

        Parameters:
            us_films (pd.DataFrame): DataFrame with American films.
            studios_df (pd.DataFrame): DataFrame with studio data.
            top_n (int): Number of top studios to display.
        """
    # Merge US films with studios
    merged_df = pd.merge(us_films, studios_df, on='id', how='left')

    # Count number of films produced by each studio
    studio_counts = merged_df['studio'].value_counts().reset_index()
    studio_counts.columns = ['studio', 'film_count']

    # Get top N studios
    top_studios = studio_counts.head(top_n)

    # Create bar chart
    plt.figure(figsize=(12, 8))
    sns.barplot(
        x='film_count',
        y='studio',
        data=top_studios,
        palette='viridis'
    )
    plt.title(f'Top {top_n} Studios by Number of Films Produced in the US')
    plt.xlabel('Number of Films Produced')
    plt.ylabel('Studio')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()
    return top_studios

# heatmap that relates the studios with the genres they produce, showing the number of films produced by each studio in each genre.
def studios_genres_heatmap(us_films,genres_df, studios_df):
    """
        Creates a heatmap showing the number of films produced by each studio in each genre.

        Parameters:
            us_films (pd.DataFrame): DataFrame with American films.
            genres_df (pd.DataFrame): DataFrame with genre data.
            studios_df (pd.DataFrame): DataFrame with studio data.
        """
    #get top ten studios by number of films produced in usa
    # Merge US films with studios
    us_films_filtered=us_films[ us_films['minute'] <= 240 ]
    us_films_studios = pd.merge(us_films_filtered, studios_df, on='id', how='left')

    # Count number of films produced by each studio
    studio_counts = us_films_studios['studio'].value_counts().reset_index()
    studio_counts.columns = ['studio', 'film_count']

    # Get top N studios
    top_studios = studio_counts.head(10)

    us_films_top_studios = us_films_studios[us_films_studios['studio'].isin(top_studios['studio'])]


    us_films_top_studios_genres = pd.merge(us_films_top_studios, genres_df, on='id', how='inner')
    # Create a pivot table counting films by studio and genre
    pivot_data = pd.pivot_table(
        us_films_top_studios_genres,
        values='id',
        index='studio',
        columns='genre',
        aggfunc='count',
        fill_value=0
    )
    # Select top 15 genres for better visualization
    top_genres = us_films_top_studios_genres['genre'].value_counts().nlargest(15).index
    pivot_data = pivot_data[top_genres]
    pivot_data = pivot_data.loc[top_studios['studio']]
    # Create heatmap
    plt.figure(figsize=(15, 10))
    sns.heatmap(
        pivot_data,
        cmap='YlOrRd',
        annot=True,
        fmt='g',
        cbar_kws={'label': 'Number of Films Produced'}
    )
    plt.title('Number of Films Produced by Top Studios in Each Genre')
    plt.xlabel('Genre')
    plt.ylabel('Studio')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.show()






    plt.show(block=False)  # Non-blocking so prints appear immediately

# OSCAR_DF: year_film,year_ceremony,ceremony,category,name,movie_title,winner
#us_films_genres: id,movie_title,year_release,tagline,description,minute,rating,country,genre
#studios_df: id(foreign key), studio
#HEATMAP OF OSCAR WINS BY GENRE AND CATEGORY
def oscar_wins_category_genre(oscars_df, us_films_genres):
    """
        Creates a heatmap showing Oscar wins by genre and category.

        Parameters:
            oscars_df (pd.DataFrame): DataFrame with Oscar data.
            us_films_genres (pd.DataFrame): DataFrame with American films and their genres.
        """
    # Merge Oscar data with US films and genres
    merged_df = pd.merge(oscars_df[oscars_df['winner'] == True],
                         us_films_genres[['movie_title', 'genre']],
                         on='movie_title',
                         how='inner')

    # Create a pivot table counting wins by genre and category
    pivot_data = pd.pivot_table(
        merged_df,
        values='winner',
        index='genre',
        columns='category',
        aggfunc='count',
        fill_value=0
    )

    # Select top 15 genres and categories for better visualization
    top_genres = merged_df['genre'].value_counts().nlargest(15).index
    top_categories = merged_df['category'].value_counts().nlargest(15).index
    pivot_data = pivot_data.loc[top_genres, top_categories]

    # Create heatmap
    plt.figure(figsize=(15, 10))
    sns.heatmap(
        pivot_data,
        cmap='YlOrRd',
        annot=True,
        fmt='g',
        cbar_kws={'label': 'Number of Oscar Wins'}
    )

    plt.title('Oscar Wins by Genre and Category')
    plt.xlabel('Oscar Category')
    plt.ylabel('Genre')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.show()

def plot_top_studios_avg_scores(us_films, studios_df, rotten_tomatoes_df, top_n=10):
    """
    Plots the average review scores of the top studios based on Rotten Tomatoes data.

    Parameters:
        us_films (pd.DataFrame): DataFrame with American films.
        studios_df (pd.DataFrame): DataFrame with studio data.
        rotten_tomatoes_df (pd.DataFrame): DataFrame with Rotten Tomatoes data.
        top_n (int): Number of top studios to display.
    """
    # Merge US films con studios
    us_films_studios = pd.merge(us_films, studios_df, on='id', how='inner')

    # Trova i top N studios per numero di film prodotti
    studio_counts = us_films_studios['studio'].value_counts().reset_index()
    studio_counts.columns = ['studio', 'film_count']
    top_studios_list = studio_counts.head(top_n)['studio'].tolist()

    # Filtra solo i top studios
    us_films_top_studios = us_films_studios[us_films_studios['studio'].isin(top_studios_list)]

    # Merge con Rotten Tomatoes per ottenere i voti
    us_films_studios_scores = pd.merge(
        us_films_top_studios,
        rotten_tomatoes_df[['movie_title', 'review_score']],
        on='movie_title',
        how='inner'
    )

    # Calcola la media dei voti per studio
    studio_avg_scores = us_films_studios_scores.groupby('studio').agg({
        'review_score': ['mean', 'count']
    }).reset_index()

    studio_avg_scores.columns = ['studio', 'avg_score', 'film_count']

    # Ordina per media voti (decrescente) mantenendo solo i top studios
    studio_avg_scores = studio_avg_scores.sort_values('avg_score', ascending=False)

    # Crea il grafico a barre
    plt.figure(figsize=(14, 8))
    bars = plt.bar(range(len(studio_avg_scores)),
                   studio_avg_scores['avg_score'],
                   color='steelblue',
                   alpha=0.8)

    # Personalizza il grafico
    plt.title(f'Rotten Tomatoes Average Scores - Top {top_n} Studios by Production', fontsize=16)
    plt.xlabel('Studio', fontsize=12)
    plt.ylabel('Rotten Tomatoes Average Scores', fontsize=12)
    plt.xticks(range(len(studio_avg_scores)),
               studio_avg_scores['studio'],
               rotation=45,
               ha='right')

    # Aggiungi i valori sopra le barre
    for i, (bar, score, count) in enumerate(zip(bars,
                                                studio_avg_scores['avg_score'],
                                                studio_avg_scores['film_count'])):
        plt.text(bar.get_x() + bar.get_width() / 2,
                 bar.get_height() + 1,
                 f'{score:.1f}\n({count} film)',
                 ha='center', va='bottom', fontsize=10)

    plt.grid(True, axis='y', alpha=0.3)
    plt.tight_layout()
    plt.show()

def studios_documentary_production(us_films, genres_df, studios_df, top_n=10):
    """
        Displays the top studios by the number of documentaries produced.

        Parameters:
            us_films (pd.DataFrame): DataFrame with American films.
            genres_df (pd.DataFrame): DataFrame with genre data.
            studios_df (pd.DataFrame): DataFrame with studio data.
            top_n (int): Number of top studios to display.
        """
    # Unisci i dati per ottenere solo i film documentari prodotti negli USA
    us_films_genres = pd.merge(us_films, genres_df, on='id')
    documentaries = us_films_genres[us_films_genres['genre'] == 'Documentary']
    documentaries_studios = pd.merge(documentaries, studios_df, on='id', how='left')

    # Conta il numero di documentari per studio
    studio_counts = documentaries_studios['studio'].value_counts().reset_index()
    studio_counts.columns = ['studio', 'documentary_count']
    top_studios = studio_counts.head(top_n)

    # Grafico a barre
    plt.figure(figsize=(12, 7))
    sns.barplot(data=top_studios, x='documentary_count', y='studio', palette='Blues_d')
    plt.title(f'Top {top_n} Studios by Documentary Production')
    plt.xlabel('Number of Documentaries Produced')
    plt.ylabel('Studio')
    plt.grid(True, axis='x', alpha=0.3)
    plt.tight_layout()
    plt.show()

def plot_studios_by_genre(us_films, genres_df, studios_df, selected_genres):
    """
    Plots the number of studios producing American films, divided by genre.

    Parameters:
        us_films (pd.DataFrame): DataFrame with American films.
        genres_df (pd.DataFrame): DataFrame with genre data.
        studios_df (pd.DataFrame): DataFrame with studio data.
        selected_genres (list): List of genres to display.
    """
    # Merge US films with genres and studios
    us_films_genres = pd.merge(us_films, genres_df, on='id')
    us_films_studios = pd.merge(us_films_genres, studios_df, on='id')

    # Filter for selected genres
    filtered_data = us_films_studios[us_films_studios['genre'].isin(selected_genres)]

    # Count the number of studios per genre
    genre_studio_counts = (
        filtered_data.groupby('genre')['studio']
        .nunique()
        .reset_index(name='studio_count')
    )

    # Plot the data
    plt.figure(figsize=(12, 8))
    sns.barplot(
        x='studio_count',
        y='genre',
        data=genre_studio_counts,
        palette='viridis'
    )
    plt.title('Number of Studios Producing American Films by Genre', fontsize=16)
    plt.xlabel('Number of Studios', fontsize=14)
    plt.ylabel('Genre', fontsize=14)
    plt.grid(True, axis='x', alpha=0.3)
    plt.tight_layout()
    plt.show()


def documentary_studios_genre_analysis(us_films, genres_df, studios_df, top_n=10):
    """
        Analyzes the genre distribution for the top studios by documentary production.

        Parameters:
            us_films (pd.DataFrame): DataFrame with American films.
            genres_df (pd.DataFrame): DataFrame with genre data.
            studios_df (pd.DataFrame): DataFrame with studio data.
            top_n (int): Number of top studios to analyze.
        """
    # Merge US films with genres and studios
    us_films_genres = pd.merge(us_films, genres_df, on='id')
    us_films_studios = pd.merge(us_films_genres, studios_df, on='id')

    # Filter for documentaries
    documentaries = us_films_studios[us_films_studios['genre'] == 'Documentary']

    # Get top N studios by documentary production
    top_studios = documentaries['studio'].value_counts().head(top_n).index

    # Filter films by top studios
    top_studios_films = us_films_studios[us_films_studios['studio'].isin(top_studios)]

    # Create a pivot table for genres and studios
    pivot_data = pd.pivot_table(
        top_studios_films,
        values='id',
        index='studio',
        columns='genre',
        aggfunc='count',
        fill_value=0
    )

    # Plot the heatmap
    plt.figure(figsize=(15, 10))
    sns.heatmap(
        pivot_data,
        cmap='YlGnBu',
        annot=True,
        fmt='d',
        cbar_kws={'label': 'Number of Films'}
    )
    plt.title('Genre Distribution for Top 10 Studios by Documentary Production')
    plt.xlabel('Genre')
    plt.ylabel('Studio')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.show()


def plot_documentary_distribution_no_outliers(us_films, genres_df, studios_df):
    """
        Plots the distribution of documentary production by studios, excluding outliers.

        Parameters:
            us_films (pd.DataFrame): DataFrame with American films.
            genres_df (pd.DataFrame): DataFrame with genre data.
            studios_df (pd.DataFrame): DataFrame with studio data.
        """
    # Merge US films with genres and studios
    us_films_genres = pd.merge(us_films, genres_df, on='id')
    us_films_studios = pd.merge(us_films_genres, studios_df, on='id')

    # Filter for documentaries
    documentaries = us_films_studios[us_films_studios['genre'] == 'Documentary']

    # Count the number of documentaries produced by each studio
    studio_doc_counts = (
        documentaries.groupby('studio')['id']
        .count()
        .reset_index(name='documentary_count')
    )

    print(studio_doc_counts.describe())

    # Identify outliers using the IQR method
    Q1 = studio_doc_counts['documentary_count'].quantile(0.25)
    Q3 = studio_doc_counts['documentary_count'].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR

    # Filter out outliers
    filtered_counts = studio_doc_counts[
        (studio_doc_counts['documentary_count'] >= lower_bound) &
        (studio_doc_counts['documentary_count'] <= upper_bound)
    ]

    # Plot the distribution without outliers
    plt.figure(figsize=(12, 8))
    sns.histplot(filtered_counts['documentary_count'], kde=True, color='skyblue', bins=20)
    plt.title('Distribution of Documentary Production by Studios (Without Outliers)', fontsize=16)
    plt.xlabel('Number of Documentaries Produced', fontsize=14)
    plt.ylabel('Frequency', fontsize=14)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()


def count_documentary_productions(us_films, genres_df):
    """
        Counts the number of documentary productions.

        Parameters:
            us_films (pd.DataFrame): DataFrame with American films.
            genres_df (pd.DataFrame): DataFrame with genre data.

        Returns:
            int: Number of documentary productions.
        """
    # Merge US films with genres
    us_films_genres = pd.merge(us_films, genres_df, on='id')

    # Filter for documentaries
    documentaries = us_films_genres[us_films_genres['genre'] == 'Documentary']

    # Count the number of documentary productions
    documentary_count = len(documentaries)

    return documentary_count

def plot_us_coproduction_corridors(movies_df, countries_df):
    """
        Visualizes co-productions between the USA and other countries as a graph.

        Parameters:
            movies_df (pd.DataFrame): DataFrame with movie data.
            countries_df (pd.DataFrame): DataFrame with country data.
        """
    # Merge per associare ogni film ai suoi paesi di produzione
    movies_countries = pd.merge(movies_df, countries_df, on='id')
    # Raggruppa i paesi per film
    film_countries = movies_countries.groupby('id')['country'].apply(list).reset_index()
    # Filtra le co-produzioni con USA
    co_productions = film_countries[film_countries['country'].apply(lambda x: 'USA' in x and len(x) > 1)]
    # Estrai le coppie (USA, altro paese)
    edges = []
    for countries in co_productions['country']:
        for c in countries:
            if c != 'USA':
                edges.append(('USA', c))
    # Conta le co-produzioni
    edge_counts = Counter(edges)
    # Crea il grafo
    G = nx.Graph()
    for (a, b), w in edge_counts.items():
        G.add_edge(a, b, weight=w)
    # Disegna il grafo
    plt.figure(figsize=(12, 8))
    pos = nx.spring_layout(G, k=0.7, seed=42)
    edges_list, weights = zip(*nx.get_edge_attributes(G, 'weight').items())
    nx.draw_networkx_nodes(G, pos, node_size=1200, node_color='lightblue')
    nx.draw_networkx_labels(G, pos, font_size=12)
    nx.draw_networkx_edges(G, pos, edgelist=edges_list, width=[w/10 for w in weights], alpha=0.7)
    plt.title('Cinematic Corridors: Co-productions between the USA and other countries')
    plt.axis('off')
    plt.tight_layout()
    plt.show()

def scatter_us_coproduction_corridors(movies_df, countries_df, top_n=15):
    """
        Creates a scatter plot showing the number of co-productions between the USA and other countries.

        Parameters:
            movies_df (pd.DataFrame): DataFrame with movie data.
            countries_df (pd.DataFrame): DataFrame with country data.
            top_n (int): Number of top countries to display.
        """
    # Merge per associare ogni film ai suoi paesi di produzione
    movies_countries = pd.merge(movies_df, countries_df, on='id')
    # Raggruppa i paesi per film
    film_countries = movies_countries.groupby('id')['country'].apply(list).reset_index()
    # Filtra le co-produzioni con USA
    co_productions = film_countries[film_countries['country'].apply(lambda x: 'USA' in x and len(x) > 1)]
    # Estrai le coppie (USA, altro paese)
    pairs = []
    for countries in co_productions['country']:
        for c in countries:
            if c != 'USA':
                pairs.append(c)
    # Conta le co-produzioni per paese
    from collections import Counter
    pair_counts = Counter(pairs)
    top_pairs = pair_counts.most_common(top_n)
    countries, counts = zip(*top_pairs)
    # Scatterplot
    plt.figure(figsize=(12, 7))
    plt.scatter(countries, counts, s=[c*10 for c in counts], c=counts, cmap='viridis', alpha=0.8)
    plt.title('Co-productions between USA and other countries')
    plt.xlabel('Country')
    plt.ylabel('Number of co-productions with USA')
    plt.xticks(rotation=45, ha='right')
    plt.colorbar(label='Number of co-productions')
    plt.tight_layout()
    plt.show()

def plot_rko_studio_comparison(us_films, studios_df):
    """
    Shows the decline of RKO Radio Pictures compared to other major studios over time.

    Parameters:
        us_films (pd.DataFrame): DataFrame with American films.
        studios_df (pd.DataFrame): DataFrame with studio data.
    """
    us_films_studios = pd.merge(us_films, studios_df, on='id', how='inner')
    us_films_studios = us_films_studios[
        (us_films_studios['year_release'] >= 1920) &
        (us_films_studios['year_release'] <= 1970)
    ]
    studios_to_compare = [
        'RKO Radio Pictures',
        'Warner Bros.',
        'Columbia Pictures',
        'Paramount Pictures',
        'Metro-Goldwyn-Mayer (MGM)'
    ]
    filtered_data = us_films_studios[us_films_studios['studio'].isin(studios_to_compare)]
    yearly_production = filtered_data.groupby(['year_release', 'studio']).size().reset_index(name='film_count')

    plt.figure(figsize=(12, 8))
    colors = {
        'RKO Radio Pictures': 'red',
        'Warner Bros.': 'blue',
        'Columbia Pictures': 'green',
        'Paramount Pictures': 'orange',
        'Metro-Goldwyn-Mayer (MGM)': 'purple'
    }

    for studio in studios_to_compare:
        studio_data = yearly_production[yearly_production['studio'] == studio]
        if studio == 'RKO Radio Pictures':
            plt.plot(studio_data['year_release'], studio_data['film_count'],
                     marker='o', label=studio, color=colors[studio], linewidth=3, markersize=6)
        else:
            plt.plot(studio_data['year_release'], studio_data['film_count'],
                     marker='s', label=studio, color=colors[studio], linewidth=2, alpha=0.7)

    plt.axvline(x=1959, color='red', linestyle='--', alpha=0.8, linewidth=2)
    plt.text(1959.5, plt.gca().get_ylim()[1] * 0.8, 'RKO fallisce\n(1959)',
             fontsize=11, color='red', fontweight='bold')
    plt.title('The Decline of RKO Radio Pictures vs Other Major Studios (1920-1970)',
              fontsize=14, fontweight='bold')
    plt.xlabel('Year', fontsize=12)
    plt.ylabel('Number of Films Produced', fontsize=12)
    plt.legend(title='Studio', loc='upper left')
    plt.grid(True, alpha=0.3)
    plt.annotate('Golden Age\nof RKO\n(1930-1940)',
                 xy=(1935, 20), xytext=(1928, 25),
                 arrowprops=dict(arrowstyle='->', color='red', alpha=0.7),
                 fontsize=10, ha='center', color='darkred')
    plt.tight_layout()
    plt.show()

def plot_rko_themes_radar(us_films, studios_df, themes_df):
    """
    Radar chart showing RKO's main themes in its final decade (1950-1960).

    Parameters:
        us_films (pd.DataFrame): DataFrame with American films.
        studios_df (pd.DataFrame): DataFrame with studio data.
        themes_df (pd.DataFrame): DataFrame with theme data.
    """
    us_films_studios = pd.merge(us_films, studios_df, on='id', how='inner')
    us_films_studios = us_films_studios[
        (us_films_studios['year_release'] >= 1920) &
        (us_films_studios['year_release'] <= 1970)
    ]
    studios_to_compare = [
        'RKO Radio Pictures',
        'Warner Bros.',
        'Columbia Pictures',
        'Paramount Pictures',
        'Metro-Goldwyn-Mayer (MGM)'
    ]
    filtered_data = us_films_studios[us_films_studios['studio'].isin(studios_to_compare)]

    rko_films = filtered_data[filtered_data['studio'] == 'RKO Radio Pictures']
    rko_themes = pd.merge(rko_films, themes_df, on='id', how='inner')

    if not rko_themes.empty:
        final_decade = rko_themes[
            (rko_themes['year_release'] >= 1950) &
            (rko_themes['year_release'] <= 1960)
        ]
        rko_final_themes = final_decade['theme'].value_counts().head(10)

        if not rko_final_themes.empty:
            themes = rko_final_themes.index.tolist()
            values = rko_final_themes.values.tolist()
            angles = np.linspace(0, 2 * np.pi, len(themes), endpoint=False).tolist()
            angles += angles[:1]
            values += values[:1]

            fig = plt.figure(figsize=(10, 8))
            ax = plt.subplot(projection='polar')
            ax.plot(angles, values, 'o-', linewidth=3, label='RKO Radio Pictures (1950-1960)', color='darkred', markersize=8)
            ax.fill(angles, values, alpha=0.35, color='lightcoral')
            ax.set_xticks(angles[:-1])
            ax.set_xticklabels(themes, fontsize=10)
            ax.set_ylim(0, max(values[:-1]) * 1.1)
            ax.set_title('Main Themes in RKO Films\n(Final Decade: 1950-1960)', fontsize=12, fontweight='bold', pad=20)
            ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
            ax.grid(True)

            for angle, value, theme in zip(angles[:-1], values[:-1], themes):
                ax.text(angle, value + max(values[:-1]) * 0.05, str(value),
                       ha='center', va='center', fontsize=9, fontweight='bold', color='darkred')
        else:
            plt.figure(figsize=(8, 6))
            plt.text(0.5, 0.5, 'No data available on RKO themes\nfor the period 1950-1960',
                     ha='center', va='center', transform=plt.gca().transAxes, fontsize=12)
            plt.title('RKO Themes (1950-1960) - Data Not Available', fontsize=12)
    else:
        plt.figure(figsize=(8, 6))
        plt.text(0.5, 0.5, 'No data available on RKO themes',
                 ha='center', va='center', transform=plt.gca().transAxes, fontsize=12)
        plt.title('RKO Themes - Data Not Available', fontsize=12)

    plt.tight_layout()
    plt.show()

def plot_rko_themes_evolution(us_films, studios_df, themes_df):
    """
    Shows the evolution of RKO themes over time.

    Parameters:
        us_films (pd.DataFrame): DataFrame with American films.
        studios_df (pd.DataFrame): DataFrame with studio data.
        themes_df (pd.DataFrame): DataFrame with theme data.
    """
    us_films_studios = pd.merge(us_films, studios_df, on='id', how='inner')
    us_films_studios = us_films_studios[
        (us_films_studios['year_release'] >= 1920) &
        (us_films_studios['year_release'] <= 1970)
    ]
    studios_to_compare = [
        'RKO Radio Pictures',
        'Warner Bros.',
        'Columbia Pictures',
        'Paramount Pictures',
        'Metro-Goldwyn-Mayer (MGM)'
    ]
    filtered_data = us_films_studios[us_films_studios['studio'].isin(studios_to_compare)]

    rko_films = filtered_data[filtered_data['studio'] == 'RKO Radio Pictures']
    rko_themes = pd.merge(rko_films, themes_df, on='id', how='inner')

    if not rko_themes.empty:
        plt.figure(figsize=(12, 8))
        rko_themes_time = rko_themes.groupby(['year_release', 'theme']).size().reset_index(name='count')
        top_rko_themes = rko_themes['theme'].value_counts().head(5).index

        for theme in top_rko_themes:
            theme_data = rko_themes_time[rko_themes_time['theme'] == theme]
            if not theme_data.empty:
                plt.plot(theme_data['year_release'], theme_data['count'],
                        marker='o', label=theme, linewidth=2)

        plt.axvline(x=1960, color='red', linestyle='--', alpha=0.8, linewidth=2)
        plt.title('Evolution of RKO Themes Over Time', fontsize=12, fontweight='bold')
        plt.xlabel('Year')
        plt.ylabel('Number of Films per Theme')
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.grid(True, alpha=0.3)
    else:
        plt.figure(figsize=(8, 6))
        plt.text(0.5, 0.5, 'No data available on RKO themes',
                 ha='center', va='center', transform=plt.gca().transAxes, fontsize=12)
        plt.title('Evolution of RKO Themes - Data Not Available', fontsize=12)

    plt.tight_layout()
    plt.show()

def plot_rko_vs_other_studios_themes(us_films, studios_df, themes_df):
    """
    Compares themes between RKO and other studios in the 1950s.

    Parameters:
        us_films (pd.DataFrame): DataFrame with American films.
        studios_df (pd.DataFrame): DataFrame with studio data.
        themes_df (pd.DataFrame): DataFrame with theme data.
    """
    us_films_studios = pd.merge(us_films, studios_df, on='id', how='inner')
    us_films_studios = us_films_studios[
        (us_films_studios['year_release'] >= 1920) &
        (us_films_studios['year_release'] <= 1970)
    ]
    studios_to_compare = [
        'RKO Radio Pictures',
        'Warner Bros.',
        'Columbia Pictures',
        'Paramount Pictures',
        'Metro-Goldwyn-Mayer (MGM)'
    ]
    filtered_data = us_films_studios[us_films_studios['studio'].isin(studios_to_compare)]

    studios_50s = filtered_data[
        (filtered_data['year_release'] >= 1950) &
        (filtered_data['year_release'] <= 1960)
    ]
    studios_themes_50s = pd.merge(studios_50s, themes_df, on='id', how='inner')
    rko_themes_50s = studios_themes_50s[studios_themes_50s['studio'] == 'RKO Radio Pictures']['theme'].value_counts().head(8)
    other_themes_50s = studios_themes_50s[studios_themes_50s['studio'] != 'RKO Radio Pictures']['theme'].value_counts().head(8)

    if not rko_themes_50s.empty and not other_themes_50s.empty:
        plt.figure(figsize=(12, 8))
        all_themes = set(rko_themes_50s.index) | set(other_themes_50s.index)
        theme_comparison = pd.DataFrame({
            'RKO': [rko_themes_50s.get(theme, 0) for theme in all_themes],
            'Altri Studios': [other_themes_50s.get(theme, 0) for theme in all_themes]
        }, index=list(all_themes))
        theme_comparison = theme_comparison.head(8)

        x = np.arange(len(theme_comparison))
        width = 0.35
        plt.bar(x - width/2, theme_comparison['RKO'], width, label='RKO', alpha=0.8, color='red')
        plt.bar(x + width/2, theme_comparison['Altri Studios'], width, label='Other Studios', alpha=0.8, color='blue')

        plt.xlabel('Themes')
        plt.ylabel('Number of Films (1950-1960)')
        plt.title('Theme Comparison: RKO vs Other Studios (1950-1960)', fontsize=12, fontweight='bold')
        plt.xticks(x, theme_comparison.index, rotation=45, ha='right', fontsize=10)
        plt.legend()
        plt.grid(True, alpha=0.3, axis='y')
    else:
        plt.figure(figsize=(8, 6))
        plt.text(0.5, 0.5, 'Insufficient data for theme comparison\nRKO vs Other Studios in the 1950s',
                 ha='center', va='center', transform=plt.gca().transAxes, fontsize=12)
        plt.title('Theme Comparison - Data Not Available', fontsize=12)

    plt.tight_layout()
    plt.show()

def plot_rko_decline_analysis(us_films, studios_df, themes_df=None):
    """
    Analyzes and visualizes the decline of RKO Radio Pictures over time.
    This function now calls 4 separate chart functions.

    Parameters:
        us_films (pd.DataFrame): DataFrame with American films.
        studios_df (pd.DataFrame): DataFrame with studio data.
        themes_df (pd.DataFrame, optional): DataFrame with theme data.
    """
    # Chart 1: Studio comparison over time
    plot_rko_studio_comparison(us_films, studios_df)

    if themes_df is not None:
        # Chart 2: RKO themes radar chart (final decade)
        plot_rko_themes_radar(us_films, studios_df, themes_df)

        # Chart 3: RKO themes evolution over time
        plot_rko_themes_evolution(us_films, studios_df, themes_df)

        # Chart 4: RKO vs other studios themes comparison
        plot_rko_vs_other_studios_themes(us_films, studios_df, themes_df)
    else:
        print("Theme data not available for detailed analysis")

def try_rotten_plot():
    movies_df = pd.read_csv('../data/clean_datasets/clean_movies_dataset.csv')
    countries_df = pd.read_csv('../data/clean_datasets/clean_countries_dataset.csv')
    genres_df = pd.read_csv('../data/clean_datasets/clean_genres_dataset.csv')
    oscars_df = pd.read_csv('../data/clean_datasets/clean_the_oscar_awards_dataset.csv')
    studios_df = pd.read_csv('../data/clean_datasets/clean_studios_dataset.csv')
    rotten_df = pd.read_csv('../data/clean_datasets/clean_rotten_tomatoes_dataset.csv')

    movies_df["movie_title"] = movies_df["movie_title"].astype("str")
    films_countries=pd.merge(movies_df, countries_df, on='id')
    us_films = films_countries[films_countries['country'] == 'USA']
    us_films_genres= pd.merge(us_films, genres_df, on='id')



    #grafici ordinati

    # da mettere insieme al grafico animato "most_important_genres_over_the_time_america_plot"
#    productions_by_genre_and_year(us_films_genres)
    #oscar_wins_category_genre(oscars_df, us_films_genres)
    # cercare un grafico intermedio tra oscar e a verage review score
#    rotten_tomatoes_american_films(rotten_df, us_films)
    #lineplot_score_by_year(rotten_df, us_films)

    #creare un collegamento tra i film americani e le lingue in cui sono stati tradotti
#    top_studios_by_films(us_films, studios_df)
#    studios_genres_heatmap(us_films,genres_df, studios_df)
#    plot_top_studios_avg_scores(us_films, studios_df, rotten_df)
    # RKO e Republic sono fallite, ma RKO ha prodotto film iconici come "King Kong" e "Citizen Kane"
    # mentre Republic ha prodotto molti film di serie B e western
    # RKO  pur essendo fallita nel 1959, ha riportato la valutazione media più alta

    # ci aspettavamo infatti valutazioni medie moderate,
    # ma questo grafico mostra che studios come Warner Bros e Columbia (top produttori) hanno una media più bassa di uno studios fallito negli anni 50-60
    # quindi RKO e Republic hanno prodotto film di alta qualità, ma non sono riusciti
    # a mantenere la loro posizione nel mercato cinematografico, mentre Warner Bros e Columbia
    # hanno continuato a prosperare e a produrre film di successo.

    #plot_rko_decline_analysis(us_films, studios_df)
    documentary_studios_genre_analysis(us_films, genres_df, studios_df)
    plot_studios_by_genre(us_films, genres_df, studios_df,
                          ["Documentary", "Drama", "Comedy", "Horror", "Action", "Thriller", "Animation", "Romance"])
    plot_documentary_distribution_no_outliers(us_films, us_films_genres, studios_df)
    documentary_count = count_documentary_productions(us_films, genres_df)
    print(f"Number of documentary productions: {documentary_count}")

#try_rotten_plot()
