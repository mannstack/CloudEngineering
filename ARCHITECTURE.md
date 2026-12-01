# Cloud Computing Architecture

```mermaid
flowchart LR
    A[Shipment CSV Dataset] --> B[Streamlit Dashboard]
    U[User CSV Upload] --> B
    B -->|Python Supabase Client / HTTPS| C[Supabase Data API]
    C --> D[(Supabase PostgreSQL)]
    D -->|Read shipment records| C
    C --> B
    B --> E[Pandas Data Cleaning and Analytics]
    E --> F[Plotly Charts, KPIs and Reports]
```

## Data flow
1. The user opens the Streamlit dashboard.
2. The app connects to Supabase using credentials stored in Streamlit secrets.
3. The user uploads the bundled shipment CSV; the app writes records to the `shipment_records` table in batches.
4. The app reads records from PostgreSQL through the Supabase Data API.
5. Pandas cleans and enriches the records; the existing KPI calculations and Plotly charts display the results.

## Components
- **Frontend and application hosting:** Streamlit Community Cloud (or local Streamlit for development).
- **Cloud database:** Supabase PostgreSQL.
- **Cloud access layer:** Supabase Data API and Python client.
- **Processing:** Python and Pandas.
- **Visualization:** Plotly Express.
