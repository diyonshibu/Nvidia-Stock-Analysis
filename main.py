#so here im importing all the necessary libraries i will need for this project 
#Im building my coursework project on plotly and Dash
# ALL OF THESE LIBRARIES MUST BE SUCCESSFULLY INSTALLED IN ORDER FOR MY PROJECT TO WORK 
import os
from threading import Timer
import webbrowser
import pandas as pd
import plotly.express as px 
from flask import send_from_directory
from dash import Dash, dcc, html, Input, Output
import dash_bootstrap_components as dbc
import statsmodels
import time

# Define the full directory path
directory = os.path.join("Artefact", "assets")

# Create the directory if it does not exist
os.makedirs(directory, exist_ok=True)

# Now define the file path
file_path = os.path.join(directory, "NVIDIA_STOCK.csv")
survey_path = os.path.join(directory, "survey.csv")

# Save the file (example)

print(f"File saved successfully at: {file_path}")

uncleaned_data = 'assets/NVIDIA_STOCK_CLEANED.csv'

print("Current working directory:", os.getcwd())
print("File exists:", os.path.exists(uncleaned_data))

try:
    dataframe = pd.read_csv(uncleaned_data, skiprows=2)
    print(f"{uncleaned_data} successfully read")
    print(dataframe.head())
except FileNotFoundError:
    print(f"The file '{uncleaned_data}' was not found")
    exit()
except pd.errors.EmptyDataError:
    print(f"The file '{uncleaned_data}' is empty")
    exit()
except pd.errors.ParserError:
    print(f"An error has occurred while parsing the file '{uncleaned_data}'.")
    exit()
except PermissionError:
    print(f"Permission denied: Cannot read the file '{uncleaned_data}'")
    exit()
except UnicodeDecodeError:
    print(f"Encoding error: The file '{uncleaned_data}' has an unsupported encoding")
    exit()
except Exception as e:
    print(f"An unexpected error occurred: {e}")
    exit()

# Debug: show raw columns/shape
print("RAW dataframe columns:", list(dataframe.columns))
print("RAW dataframe shape:", dataframe.shape)

# Drop any pandas-created 'Unnamed' columns (common when CSV contains an index column)
dataframe = dataframe.loc[:, ~dataframe.columns.str.match(r'^Unnamed')]

# If still more than 7 columns, assume the last 7 are the actual data columns and keep them
if dataframe.shape[1] > 7:
    dataframe = dataframe.iloc[:, -7:]
# If fewer than 7 columns, raise a clear error
if dataframe.shape[1] < 7:
    raise ValueError(f"Expected at least 7 data columns after cleaning, got {dataframe.shape[1]}. Columns: {list(dataframe.columns)}")

# Now rename safely (7 column names)
dataframe.columns = ['Date', 'Adj Close', 'Close', 'High', 'Low', 'Open', 'Volume']
dataframe.insert(0, 'Index', 'NVDA')
dataframe = dataframe[['Index', 'Date', 'Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']]
numeric_columns = ['Open', 'High', 'Low', 'Close', 'Adj Close']
for col in numeric_columns:
    dataframe[col] = pd.to_numeric(dataframe[col], errors='coerce') 
    indexes = dataframe['Index'].unique()
    print(indexes)

dataframe['Volume'] = pd.to_numeric(dataframe['Volume'], errors='coerce', downcast='integer')

dataframe[numeric_columns] = dataframe[numeric_columns].round(5)

dataframe.to_csv('Artefact/assets/NVIDIA_STOCK_CLEANED.csv', index=False)
print("cleaned CSV saved as 'Artefact/assets/NVIDIA_STOCK_CLEANED.csv'")
time.sleep(7)

dataset = "Artefact/assets/NVIDIA_STOCK_CLEANED.csv"
dataset_filename = dataset.split("/")[-1]
survey_file = "assets/survey.csv"
survey_filename = survey_file.split("/")[-1]
print(survey_filename, dataset_filename)

try:
    data = pd.read_csv(dataset) 
    print(f"{dataset_filename} successfully read")
    print(data.head()) 
except FileNotFoundError:
    print(f"The file '{dataset_filename}' was not found")
    exit()
except pd.errors.EmptyDataError:
    print(f"The file '{dataset_filename}' is empty")
    exit()
except pd.errors.ParserError:
    print(f"An error has occurred while parsing the file '{dataset_filename}'.")
    exit()

try:
    survey_data = pd.read_csv(survey_file)
    print(os.path.basename(survey_file), "successfully read")
    print(survey_data.head())
except FileNotFoundError:
    print(f"The file '{survey_filename}' was not found")
    exit()
except pd.errors.EmptyDataError:
    print(f"The file '{survey_filename}' is empty")
    exit()
except pd.errors.ParserError:
    print(f"An error has occurred while parsing the file '{survey_filename}'.")
    exit()

data['Date'] = pd.to_datetime(data['Date'])
data = data.dropna(subset=['Close'])

required_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Index']
for col in required_columns:
    if col not in data.columns:
        raise KeyError(f'This dataset does not contain the required column: {col}')

#here im checking if the survey data has the required columns for the charts
required_survey_columns = ['Age', 'Gender']
for col in required_survey_columns:
    if col not in survey_data.columns:
        raise KeyError(f'The survey dataset does not contain the required column: {col}. Available columns: {list(survey_data.columns)}')

app = Dash(__name__, external_stylesheets=['assets/index.css', dbc.themes.BOOTSTRAP])

@app.server.route('/open-html')
def serve_html():
    return send_from_directory(os.getcwd(), 'Artefact/survey.html')

@app.server.route('/suggestion-html')
def serve_suggestion_html():
    return send_from_directory(os.getcwd(), 'Artefact/suggestion.html')

app.layout = dbc.Container([
    html.Div(children=[
        html.H1("Nvidia Stock Analysis", className="text-center my-4", style={'color': 'white', 'background-color': 'black', 'font-family': 'Vogue'}),
        html.Div(children=[
            html.A("SURVEY", href="/open-html", target="_blank", style={'position': 'absolute','top': '20px','right': '20px','color': 'white','text-decoration': 'none','font-weight': 'bold'})
        ], style={'position': 'relative'}),
        html.Div(children=[
            html.A("SUGGESTION", href="/suggestion-html", target="_blank", style={'position': 'absolute','top': '20px','right': '300px','color': 'white','text-decoration': 'none','font-weight': 'bold'})
        ], style={'position': 'relative'}),
        dbc.Col([
            html.Label("Select Date Range:", className="label", style={'color': 'white'}),
            dcc.DatePickerRange(
                id='date-picker',
                min_date_allowed=data['Date'].min(),
                max_date_allowed=data['Date'].max(),
                start_date=data['Date'].min(),
                end_date=data['Date'].max(),
                style={"textAlign": "center", "padding": "20px"}
            )
        ], width=4)
    ]),

    html.Hr(className="hr"), 

    # Graph components
    dbc.Row([ 
        dbc.Col(html.Div(dcc.Graph(id='line-chart'), className="graph-container"), width=12),
    ]),
    html.Div([
        html.P(id='line-graph-text', 
               children="This line graph displays NVIDIA stock prices over the selected time period. The x-axis represents time, while the y-axis shows the stock price in dollars. Key points and patterns in the graph can indicate price increases (upward slopes), decreases (downward slopes), or periods of stability (flat lines). Analysts such graphs like this to assess performance, identify trends, and predict future movements in the stock market.", 
               className="graph-text")
    ]),

    dbc.Row([
        dbc.Col(html.Div(dcc.Graph(id='histogram'), className="graph-container"), width=12)
    ]),
    html.Div([
        html.P(id='histogram-text', 
               children="A close price distribution bar graph shows how often the stock's closing prices fall within specific price ranges. The x-axis represents price intervals, while the y-axis shows the frequency of closing prices in each range. Taller bars indicate price ranges where the stock frequently closed, and shorter bars represent less common ranges. This graph helps identify trends, such as where prices are most concentrated, signaling stability or preference. A spread-out distribution suggests higher volatility, while tightly clustered bars indicate less fluctuation.", 
               className="graph-text",)
    ]),

    dbc.Row([
        dbc.Col(html.Div(dcc.Graph(id='scatter-plot'), className="graph-container"), width=6),
        dbc.Col(html.Div(dcc.Graph(id='3d-scatter-plot'), className="graph-container"), width=6)
    ]),
    html.Div([
        html.P(id='scatter-plot-text', 
               children="A 3D scatter plot for which the x-axis as the opening price, y-axis as the low price, and z-axis as the high price, shows the relationship between these daily price metrics. Each point represents a single trading day, highlighting how the stock's opening price corresponds to its high and low prices. A broader spread of points indicates greater daily volatility in price movements. ", 
               className="graph-text",)
    ]),
    dbc.Row([
        dbc.Col(html.Div(dcc.Graph(id='age-distribution'), className="graph-container"), width=6),
        dbc.Col(html.Div(dcc.Graph(id='gender-distribution'), className="graph-container"), width=6)
    ]),
    html.Div([
        html.P(id='survey-charts-text', 
               children="These charts show the age and gender distribution of survey respondents. The age distribution helps understand the demographic breakdown of participants, while the gender distribution provides insights into the gender representation in the survey.", 
               className="graph-text")
    ]),
], fluid=True)

@app.callback(
    [
        Output('line-chart', 'figure'),
        Output('histogram', 'figure'),
        Output('scatter-plot', 'figure'),
        Output('3d-scatter-plot', 'figure'),
        Output('age-distribution', 'figure'),
        Output('gender-distribution', 'figure')
    ],
    [
        Input('date-picker', 'start_date'),
        Input('date-picker', 'end_date')
    ]
)

def update_graphs(start_date, end_date):
    filtered_data = data[(data['Date'] >= start_date) & (data['Date'] <= end_date)]
    line_fig = px.line(filtered_data, x='Date', y='Close', title='Close Price Over Time', template="plotly_dark")
    hist_fig = px.histogram(filtered_data, x='Close', nbins=50, title='Distribution of Close Prices', template="plotly_dark")
    scatter_fig = px.scatter(filtered_data, x='Low', y='High', title='Low vs High Prices', trendline='ols', template="plotly_dark")
    scatter_3d_fig = px.scatter_3d(filtered_data, x='Open', y='Low', z='High', color='Close', title='3D Scatter of Open, Low, and High Prices', template="plotly_dark")
    age_dist = survey_data['Age'].value_counts().sort_index()
    age_fig = px.bar(x=age_dist.index, y=age_dist.values, title='Age Distribution of Survey Respondents', labels={'x': 'Age', 'y': 'Count'}, template="plotly_dark")
    gender_dist = survey_data['Gender'].value_counts()
    gender_fig = px.bar(x=gender_dist.index, y=gender_dist.values, title='Gender Distribution of Survey Respondents', labels={'x': 'Gender', 'y': 'Count'}, template="plotly_dark")

    return line_fig, hist_fig, scatter_fig, scatter_3d_fig, age_fig, gender_fig

def open_browser():
    if not os.environ.get("WERKZEUG_RUN_MAIN"):
        webbrowser.open_new('http://127.0.0.1:1222/')

# Run the app
if __name__ == '__main__':
    Timer(1, open_browser).start()
    app.run(debug=False, port=1222)