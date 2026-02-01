from database.connection import database_config,cursor
#creating tables function defination 
def create_tables():
    users_table_query = """
                       CREATE TABLE USERS(
                        USERID INT AUTO_INCREMENT,
                        USERNAME VARCHAR(40),
                        EMAIL VARCHAR(50) NOT NULL UNIQUE,
                        PASSWORD VARCHAR(30),
                        PRIMARY KEY(USERID)
                        )"""
    cursor.execute(users_table_query)
    database_config.commit()
    print("Tables created successfully")