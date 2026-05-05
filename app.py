from flask import Flask, render_template
import mysql.connector
import pandas as pd
import json

app = Flask(__name__)

def get_db_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="",
        database="courier_pro",
        port=3306
    )

@app.route('/')
def index():
    try:
        conn = get_db_connection()
        
        # --- 1. Financial Analytics (Rider Transactions) ---
        # Rider ko kitna commission aur fuel allowance mila
        fin_query = "SELECT description, SUM(amount) as total FROM rider_transactions GROUP BY description"
        fin_df = pd.read_sql(fin_query, conn)
        
        # --- 2. Operational Funnel (Shipment Status) ---
        # Tracking logs aur shipments se operational flow
        status_query = "SELECT status, COUNT(*) as count FROM shipments GROUP BY status ORDER BY count DESC"
        status_df = pd.read_sql(status_query, conn)
        
        # --- 3. Market Share (City Analysis) ---
        city_query = "SELECT receiver_city as city, COUNT(*) as total FROM shipments WHERE receiver_city != '' GROUP BY receiver_city"
        city_df = pd.read_sql(city_query, conn)
        city_df['percentage'] = ((city_df['total'] / city_df['total'].sum()) * 100).round(2)
        
        # --- 4. KPIs (Key Performance Indicators) ---
        total_shipments = city_df['total'].sum()
        avg_rating_query = "SELECT AVG(rating) as rating FROM shipments WHERE rating IS NOT NULL"
        avg_rating = pd.read_sql(avg_rating_query, conn).iloc[0]['rating'] or 0
        
        pending_withdrawals = pd.read_sql("SELECT SUM(amount) as total FROM withdrawal_requests WHERE status='Pending'", conn).iloc[0]['total'] or 0

        conn.close()
        
        return render_template('index.html', 
                               analytics=city_df.to_dict(orient='records'),
                               status_data=status_df.to_dict(orient='records'),
                               finance=fin_df.to_dict(orient='records'),
                               kpis={
                                   'total': total_shipments,
                                   'rating': round(avg_rating, 1),
                                   'payouts': pending_withdrawals
                               })
    except Exception as e:
        return f"BI Engine Error: {str(e)}"

if __name__ == '__main__':
    app.run(debug=True, port=5001)