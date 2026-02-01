import mysql.connector as SQLC

database_config = SQLC.connect(
    host='localhost',
    user='root',
    password='Mysql',
    port=3306
)

cursor = database_config.cursor()

# create database safely
cursor.execute("CREATE DATABASE IF NOT EXISTS APPLE")

# select database
cursor.execute("USE APPLE")

# create table
fruits_table_query = """
CREATE TABLE IF NOT EXISTS FRUITS(
    ID INT PRIMARY KEY AUTO_INCREMENT,
    NAME VARCHAR(30),
    PRICE INT
)
"""
cursor.execute(fruits_table_query)

print(" Database & Table ready successfully")