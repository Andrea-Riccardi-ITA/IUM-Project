import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.animation import FuncAnimation
import requests
import plotly.express as px

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette('Set2')
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 12


eastern_countries = [
    'Afghanistan', 'Armenia', 'Azerbaijan', 'Bahrain', 'Bangladesh', 'Bhutan', 'Brunei Darussalam', 'Cambodia',
    'China', 'Cyprus', 'Georgia', 'India', 'Indonesia', 'Iran', 'Iraq', 'Israel', 'Japan', 'Jordan',
    'Kazakhstan', 'Kuwait', 'Kyrgyzstan', "Lao People's Democratic Republic", 'Lebanon', 'Malaysia', 'Maldives', 'Mongolia',
    'Myanmar', 'Nepal', 'North Korea', 'Oman', 'Pakistan', 'State of Palestine', 'Philippines', 'Qatar',
    'Russian Federation', 'Saudi Arabia', 'Singapore', 'South Korea', 'Sri Lanka', 'Syrian Arab Republic', 'Taiwan', 'Tajikistan',
    'Thailand', 'Timor-Leste', 'Turkey', 'Turkmenistan', 'United Arab Emirates', 'Uzbekistan',
    'Vietnam', 'Yemen'
]

western_countries = [
    'Andorra', 'Antigua and Barbuda', 'Argentina', 'Australia', 'Austria', 'Bahamas', 'Barbados',
    'Belgium', 'Belize', 'Bolivia', 'Brazil', 'Canada', 'Chile', 'Colombia', 'Costa Rica', 'Croatia',
    'Cuba', 'Cyprus', 'Czechia', 'Denmark', 'Dominica', 'Dominican Republic', 'Ecuador',
    'El Salvador', 'Estonia', 'Finland', 'France', 'Germany', 'Greece', 'Grenada', 'Guatemala',
    'Haiti', 'Honduras', 'Hungary', 'Iceland', 'Ireland', 'Italy', 'Jamaica', 'Latvia',
    'Liechtenstein', 'Lithuania', 'Luxembourg', 'Malta', 'Mexico', 'Monaco', 'Netherlands',
    'New Zealand', 'Nicaragua', 'Norway', 'Panama', 'Paraguay', 'Peru', 'Poland', 'Portugal',
    'Saint Kitts and Nevis', 'Saint Lucia', 'Saint Vincent and the Grenadines', 'San Marino', 'Slovakia', 'Slovenia', 'Spain',
    'Suriname', 'Sweden', 'Switzerland', 'Trinidad and Tobago', 'UK', 'USA',
    'Uruguay', 'Vatican City', 'Bolivarian Republic of Venezuela'
]


def classify_region(country):
    if country in eastern_countries:
        return 'Eastern'
    elif country in western_countries:
        return 'Western'
    else:
        return 'Other'

def total_global_productions_plot(yearly_productions):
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
    # Pulizia dati
    us_films_genres = us_films_genres.dropna(subset=['year_release', 'genre'])
    us_films_genres = us_films_genres[us_films_genres['year_release'].astype(str).str.isnumeric()]
    us_films_genres['year_release'] = us_films_genres['year_release'].astype(int)
    us_films_genres = us_films_genres[
        (us_films_genres['year_release'] >= 1900) &
        (us_films_genres['year_release'] <= 2023)
        ]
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

        ax.set_title(f'Generi più importanti ({int(decade)}-{int(decade+9)})')
        ax.set_xlabel('Numero di produzioni')
        ax.set_ylabel('Genere')
        ax.grid(True, axis='x', alpha=0.3)
        plt.tight_layout()

    ani = FuncAnimation(fig, update, frames=decades, interval=2000, blit=False, repeat=True)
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
    Plots yearly genre trends and overlays shaded historical periods.['Comedy', 'Adventure', 'Thriller', 'Drama', 'Science Fiction', 'Action', 'Music', 'Romance', 'History', 'Crime', 'Animation', 'Mystery', 'Horror', 'Family', 'Fantasy', 'War', 'Western', 'TV Movie', 'Documentary']
    Parameters:
        us_films_genres (pd.DataFrame): DataFrame with ['year_release', 'genre'].
        historical_periods_df (pd.DataFrame): DataFrame with ['start_year', 'end_year', 'event_name', 'category'].
        top_n_genres (int): Number of top genres to plot.
    """

    us_films_genres = us_films_genres[
        (us_films_genres['year_release'] >= 1900) &
        (us_films_genres['year_release'] <= 2023)
        ]

    # Clean & prepare data
    df = us_films_genres.dropna(subset=['year_release', 'genre']).copy()
    df = df[df['year_release'].astype(str).str.isnumeric()]
    df['year_release'] = df['year_release'].astype(int)

    genre_counts_by_year = (
        df.groupby(['year_release', 'genre'])
        .size()
        .reset_index(name='count')
    )

    top_genres = genre_counts_by_year.groupby('genre')['count'].sum().nlargest(top_n_genres).index
    top_genres=["Western","War","Animation","Comedy", "Horror"]

    fig, ax = plt.subplots(figsize=(15, 8))

    # Plot each top genre
    for genre in top_genres:
        subset = genre_counts_by_year[genre_counts_by_year['genre'] == genre]
        ax.plot(subset['year_release'], subset['count'], label=genre)

    # Shade historical periods
    for _, row in historical_periods_df.iterrows():
        ax.axvspan(row['start_year'], row['end_year'],
                   color='gray', alpha=0.15)  # transparent shading
        mid_point = (row['start_year'] + row['end_year']) / 2
        ax.text(mid_point, ax.get_ylim()[1] * 0.9, row['event_name'],
                ha='center', va='top', fontsize=8, rotation=90, alpha=0.7)

    # Labels & style
    ax.set_title("US Film Genre Trends with Historical Periods", fontsize=16)
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of Productions")
    ax.legend(title="Genres")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

def plot_us_films_world_distribution(movies_countries, releases_df):
    """
    Mostra una mappa interattiva dei paesi (esclusi gli USA) in cui sono stati distribuiti i film prodotti negli USA.
    """
    # Filtra i film prodotti negli USA
    us_films = movies_countries[movies_countries['country'] == 'USA'][['id']]

    # Unisci con releases_df per ottenere i paesi di distribuzione
    us_releases = pd.merge(us_films, releases_df, on='id')

    # Conta il numero di film americani rilasciati per paese
    release_counts = us_releases['country'].value_counts().reset_index()
    release_counts.columns = ['country', 'us_films_released']

    # Escludi gli USA dalla mappa
    release_counts = release_counts[release_counts['country'] != 'USA']

    # Mappa coropletica con dimensioni maggiori e colori più evidenti
    fig = px.choropleth(
        release_counts,
        locations='country',
        locationmode='country names',
        color='us_films_released',
        color_continuous_scale='Viridis',
        title='Distribuzione mondiale dei film prodotti in America (esclusi gli USA)',
        labels={'us_films_released': 'Film USA distribuiti'},
        width=1200,
        height=700
    )
    fig.update_geos(showcoastlines=True, showland=True, fitbounds="locations")
    fig.update_layout(coloraxis_colorbar=dict(title="Film USA distribuiti", len=0.75, thickness=25))
    fig.show()


def plot_top_languages_trend_for_us_films(movies_countries, languages_df, top_n=10):
    """
    Line chart statico: mostra l'andamento delle top lingue (escluso inglese) in cui i film americani sono tradotti per decade.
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
    plt.title(f"Andamento delle top {top_n} lingue (escluso inglese) in cui i film americani sono tradotti per decade")
    plt.xlabel("Decade")
    plt.ylabel("Numero di film")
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
    Grafico a barre animato che mostra la "gara" tra i paesi produttori di film nel tempo.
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

        ax.set_title(f'Produzione Cinematografica Cumulativa per Paese - {year}', fontsize=16)
        ax.set_xlabel('Numero Totale di Film Prodotti')
        ax.grid(True, axis='x', alpha=0.3)
        ax.set_xlim(0, max(year_data['count']) * 1.15)

    years = list(range(start_year, end_year + 1, 2))  # ogni 2 anni per velocità
    ani = FuncAnimation(fig, update, frames=years, interval=200, repeat=True)

    return ani