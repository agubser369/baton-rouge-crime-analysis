# Baton Rouge Crime Data Engineering Project

## Project Overview

This project demonstrates an end-to-end data engineering
workflow using Python and SQL to extract, transform, load,
validate, and analyze publicly available police crime
incident data from Baton Rouge, Louisiana.

The objective is to transform a raw dataset into a
structured, queryable SQLite database while implementing
data cleaning, quality assurance, and reproducible
data processing practices.

## Tools and Technologies

- Python 3.13.5
- Pandas
- SQLite
- SQL
- Git
- GitHub
- Visual Studio Code
- Python Virtual Environment (venv)

## Data Engineering Workflow

Raw CSV Dataset
    → Python Extraction
    → Data Cleaning and Transformation
    → SQLite Database
    → Data Quality Validation
    → SQL Analysis

## ETL Pipeline

### Extract

- Import the original CSV dataset using Pandas.
- Examine dataset dimensions, column names, data types,
  missing values, and duplicate records.

### Transform

- Standardize column names using snake_case conventions.
- Remove exact duplicate records.
- Remove completely empty columns.
- Standardize date and ZIP code formats.
- Remove unnecessary whitespace.
- Preserve original incident and charge identifiers.
- Handle missing values without introducing artificial data.
- Validate transformed record counts.

### Load

- Export the cleaned dataset as a CSV file.
- Load transformed data into a SQLite database.
- Create structured database tables.
- Implement a generated primary key.
- Create a database index for date-based queries.
- Validate database record counts against the transformed dataset.
- Automatically generate a data quality report.

## Pipeline Results

| Metric | Result |
|---|---:|
| Original records | 200,524 |
| Original columns | 27 |
| Exact duplicates removed | 2,918 |
| Duplicate removal rate | 1.46% |
| Empty columns removed | 1 |
| Cleaned records | 197,606 |
| Database records loaded | 197,606 |
| Unique incident numbers | 140,190 |
| Unique charge IDs | 197,360 |
| Record count validation | Passed |
| Cleaned columns | 26 |
| Source records retained | 98.54% |
| Repeated charge ID occurrences | 246 |

## Project Deliverables

- [Python ETL Pipeline](src/etl_pipeline.py)
- [SQL Analysis Queries](sql/queries.sql)
- [Data Quality Report](results/data_quality_report.md)
- [SQL Query Results](results/sql_query_results.txt)
- [Python Dependencies](requirements.txt)

## SQL Analysis

SQL queries were developed to examine:

- Total records and unique identifiers
- Annual record distributions
- Most frequently recorded statute categories
- Repeated charge identifiers
- Geographic distributions by police district

## Key Findings

- The ETL pipeline successfully processed 200,524
  source records into 197,606 cleaned database records.
- Theft was the most frequently recorded statute
  category, with 51,775 records.
- Database record counts matched the transformed dataset.
- Historical date anomalies, repeated charge identifiers,
  and inconsistent district values were identified.

## Data Quality Limitations

Potentially inaccurate historical dates and repeated
charge identifiers were retained to avoid removing
potentially valid information without source verification.

Individual records do not necessarily represent unique
crime incidents. Additionally, 2026 represents a partial
reporting year.

## Repository Structure

    baton-rouge-crime-analysis/
    ├── src/
    │   └── etl_pipeline.py
    ├── sql/
    │   └── queries.sql
    ├── results/
    │   ├── data_quality_report.md
    │   └── sql_query_results.txt
    ├── .gitignore
    ├── requirements.txt
    ├── LICENSE
    └── README.md

Raw datasets, processed datasets, local database files,
and virtual environments are excluded from version control.

## Reproducing the Project

Clone the repository:

    git clone https://github.com/agubser369/baton-rouge-crime-analysis.git
    cd baton-rouge-crime-analysis

Create and activate a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install dependencies:

    python -m pip install -r requirements.txt

Create the required local directories:

    mkdir -p data/raw data/processed database results

Place the original dataset in the data/raw directory:

    Baton_Rouge_Police_Crime_Incidents_20260623.csv

Execute the ETL pipeline:

    python src/etl_pipeline.py

Execute the SQL queries:

    sqlite3 -header -column database/crime_data.db < sql/queries.sql

## Data Source

- **Dataset:** Baton Rouge Police Crime Incidents
- **Provider:** Baton Rouge Police Department
- **Platform:** Open Data Baton Rouge
- **Dataset Snapshot:** June 23, 2026
- **Source File:** Baton_Rouge_Police_Crime_Incidents_20260623.csv
- **Source URL:** [Baton Rouge Police Crime Incidents](https://data.brla.gov/Public-Safety/Baton-Rouge-Police-Crime-Incidents/pbin-pcm7/about_data)

The dataset contains reported crime records beginning
January 1, 2021, within the City of Baton Rouge.

The original dataset is excluded from this repository.
Users can obtain the dataset through the source link
using the Export option.

Because the source dataset is regularly updated,
newer downloads may produce different results from
those documented in this project.

## Skills Demonstrated

- Data extraction and ingestion
- ETL pipeline development
- Data cleaning and transformation
- Data profiling
- Data quality assurance
- Database integration
- SQL aggregation and analysis
- Dependency management
- Git version control
- Technical documentation

## License

Project source code is licensed under the MIT License.
Source data remains subject to its original terms of use.
