import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette('Set2')
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 12

movies = pd.read_csv('../data/clean_datasets/clean_movies_dataset.csv')
movies_df = pd.read_csv('../data/clean_datasets/clean_movies_dataset.csv')
countries_df = pd.read_csv('../data/clean_datasets/clean_countries_dataset.csv')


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
    #total_other=total_eastern+total_western+ yearly_productions['Other'].sum()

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



#MAIN TO TEST THE FUNCTIONALITY
countries_df['region'] = countries_df['country'].apply(classify_region)

# Merging datasets to get production region of movies
production_data = pd.merge(movies_df, countries_df, left_on='id', right_on='id')

# Filter for Eastern and Western regions
production_data = production_data[production_data['region'].isin(['Eastern', 'Western', 'Other'])]

# Counting movies per region
yearly_production = production_data.groupby(['year_release', 'region']).size().unstack(fill_value=0)

# Creating time span for production country analysis
yearly_production = yearly_production[(yearly_production.index >= 1930) & (yearly_production.index <= 2023)]
yearly_production.tail()


total_global_productions_plot(yearly_production)






