from bs4 import BeautifulSoup
import requests
import pandas as pd

URL = "https://www.scrapethissite.com/pages/forms/"
HEADERS = {"User-Agent": "Mozilla/5.0"}

def fetch_page(url):
    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        return response.text
    except requests.exceptions.RequestException as e:
        print("Error fetching page:", e)
        return None

def parse_data(html):
    soup = BeautifulSoup(html, "html.parser")
    rows = soup.find_all("tr", class_="team")

    data_list = []

    for row in rows:
        cols = row.find_all("td")
        data = [col.text.strip() for col in cols]

        # keep structure safe
        if len(data) == 8:
            data_list.append(data)

    return data_list

def clean_and_process(data_list):
    columns = ['Team','Year','Wins','Losses','Win%','Goals For','Goals Against','+/-']
    df = pd.DataFrame(data_list, columns=columns)

    # convert numeric columns
    numeric_cols = ['Wins','Losses','Win%','Goals For','Goals Against','+/-']
    df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, errors='coerce')

    # drop bad rows
    df.dropna(inplace=True)

    # sort data
    df = df.sort_values(by='Wins', ascending=False)

    return df

def export_data(df):
    df.to_excel("teams_full_data.xlsx", index=False)
    df.to_csv("teams_full_data.csv", index=False)

    # top 10 teams (this is what impresses clients)
    top_10 = df.head(10)
    top_10.to_excel("top_10_teams.xlsx", index=False)

def main():
    html = fetch_page(URL)
    if html:
        data = parse_data(html)
        df = clean_and_process(data)
        export_data(df)
        print("✅ Project completed successfully!")

if __name__ == "__main__":
    main()