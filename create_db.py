import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

conn = sqlite3.connect("olist.db")

query = """
SELECT SUM(payment_value) as total_revenue
FROM order_payments;
"""

df = pd.read_sql_query(query, conn)
print(df)



#Revenue montlhy

query2 = """
SELECT 
    strftime('%Y-%m', o.order_purchase_timestamp) as month,
    SUM(p.payment_value) as revenue
FROM orders o
JOIN order_payments p 
ON o.order_id = p.order_id
GROUP BY month
ORDER BY month;
"""

monthly_revenue = pd.read_sql_query(query2, conn)

print(monthly_revenue.head())

#
query3 = """
SELECT 
    MIN(order_purchase_timestamp) as first_date,
    MAX(order_purchase_timestamp) as last_date
FROM orders;
"""

dates = pd.read_sql_query(query3, conn)


print(dates)

print(monthly_revenue.head())

#Active customers per month
query4 = """
SELECT 
    strftime('%Y-%m', order_purchase_timestamp) as month,
    COUNT(DISTINCT customer_id) as active_customers
FROM orders
WHERE strftime('%Y-%m', order_purchase_timestamp) < '2018-10'
GROUP BY month
ORDER BY month;
"""
active_customers = pd.read_sql_query(query4, conn)
#Merge revenue + active customers
metrics = pd.merge(monthly_revenue, active_customers, on="month")
metrics = metrics[metrics["month"] >= "2017-01"]
print(metrics.head())

#ARPU = Revenue / Active clients
metrics["arpu"] = metrics["revenue"] / metrics["active_customers"]

#Growth = percentage change vs. previous month

metrics["growth_%"] = metrics["revenue"].pct_change() * 100
print(metrics.head(10))

conn.close()
print(active_customers.head())
#Graphics
plt.figure()
plt.plot(metrics["month"], metrics["revenue"])
plt.xticks(rotation=45)
plt.title("Monthly Revenue")
plt.tight_layout()
plt.show()