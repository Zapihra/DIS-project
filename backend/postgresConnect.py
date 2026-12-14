import psycopg2
import sys

def connectionOpen():
    #opening connection to postgres
    conn_string = "host='localhost' dbname='PetStagram' user='postgres' password='Admin'"

    try:
        conn = psycopg2.connect(conn_string)

        return conn

    except Exception as e:
        raise Exception(e)    

def connectionClose(conn):
    # closing connection
    conn.close()
    return       

'''def postgreRead(productInfo, orderInfo, transactionInfo):

    conn = connectionOpen()
    cursor = conn.cursor()

    
    #finding out if what is wanted to read from postgre
    if productInfo != "":
        idCheck = productInfo.split("P")
            
        if idCheck[0] == "" and idCheck[1].isdigit():
            cursor.execute("""SELECT * FROM product WHERE "Product_ID" = (%s)""", (productInfo,))
        else:
            cursor.execute("""SELECT * FROM product WHERE "Product_Name" = (%s)""", (productInfo,))

    elif transactionInfo != "":
        cursor.execute("""SELECT * FROM "trasnactionInfo" WHERE "Transaction_ID" = (%s)""", (transactionInfo,))

    elif orderInfo != "":
        cursor.execute("""SELECT * FROM "orderInfo" WHERE "Order_ID" = (%s)""", (orderInfo,))

    records = cursor.fetchall()

    #printing records
    if len(records) == 1:
        print(records)

    elif len(records) > 1:
        for record in records:
            print(record)
    else:
        print("No data")

    connectionClose(conn)
    return

def postgeReadWide(searchInfo, searchValue):

    conn = connectionOpen()
    cursor = conn.cursor()
    listOfHeadersTransactionInfo = [ #transaction headers
        "Transaction_ID", "Store_ID", "Payment_Method", 
        "Order_Status", "Shipping_Method", "Delivery_Days",
        "Return_Flag", "Return_Reason", "Sales_Representative", "Promotion_Code",
        "Customer_Rating", "Inventory_Level"]

    listOfHeadersProduct = [ #product headers
        "Product_ID","Product_Name", "Product_Category", "Product_Subcategory"]

    listOfHeadersOrderInfo = [ #order headers
        "Order_ID", "Unit_Price", "Discount_Percentage", "Sales_Amount", "Cost_Amount",
        "Profit", "Order_Year", "Sales_Channel", "Quantity"]

    listOfIntegerHeaders = ["Quantity", "Order_Year"]

    #finding out if search value is integer, float or string
    if searchValue.isdigit() and searchInfo in listOfIntegerHeaders:
        searchValue = int(searchValue)
    elif searchValue.isdigit():
        searchValue = float(searchValue)

    #printing what is found about the header
    if searchInfo in listOfHeadersTransactionInfo:
        #header found in transaction
        query = """SELECT * FROM "transactionInfo" WHERE "{searchInfo}" = %s""".format(searchInfo=searchInfo)
        cursor.execute(query, (searchValue,))

        records = cursor.fetchall()
                
        if len(records) == 1:
            print(records)
        elif len(records) > 1:
            for record in records:
                print(record)

    if searchInfo in listOfHeadersProduct:
        #header found in product
        query = """SELECT * FROM product WHERE "{searchInfo}" = %s""".format(searchInfo=searchInfo)
        cursor.execute(query, (searchValue,)) 

        records = cursor.fetchall()
                
        if len(records) == 1:
            print(records)
        elif len(records) > 1:
            for record in records:
                print(record)

    if searchInfo in listOfHeadersOrderInfo:
        #header found in order
        query = """SELECT * FROM "orderInfo" WHERE "{searchInfo}" = %s""".format(searchInfo=searchInfo)
        cursor.execute(query, (searchValue))

        records = cursor.fetchall()
                
        if len(records) == 1:
            print(records)
        elif len(records) > 1:
            for record in records:
                print(record)    

    elif searchInfo not in listOfHeadersTransactionInfo and searchInfo not in listOfHeadersProduct and searchInfo not in listOfHeadersOrderInfo:
        print("No data in postgreSQL")

    connectionClose(conn)
    return

def postgreWrite(choise, info):
    #writing to postgres
    conn = connectionOpen()
    cursor = conn.cursor()

    if choise == 3:
        #adding new product if it doesn't exist
        query = """SELECT * FROM product WHERE "Product_ID" = %s"""
        cursor.execute(query, (info[0],))
    
        records = cursor.fetchall()
                
        if len(records) >= 1:
            connectionClose(conn)
            return
        else:
            cursor.execute("""INSERT INTO product ("Product_ID", "Product_Name", "Product_Category", "Product_Subcategory") VALUES (%s, %s, %s, %s)""",
            (info[0], info[1], info[2], info[3]))
            conn.commit()

    if choise == 5:
        #adding new order if it doesn't already exist
        query = """SELECT * FROM "orderInfo" WHERE "Order_ID" = (%s) AND "Product_ID" = (%s)"""
        cursor.execute(query, (info[0], info[9]))

        records = cursor.fetchall()

        if len(records) >= 1:
            #print("Order with this ID and product already exists")
            connectionClose(conn)
            return
        else:
            cursor.execute("""INSERT INTO "orderInfo" ("Order_ID", "Unit_Price", "Discount_Percentage", "Sales_Amount", "Cost_Amount", "Profit", "Order_Year", "Sales_Channel", "Quantity", "Product_ID") \
                VALUES ((%s), (%s), (%s), (%s), (%s), (%s), (%s), (%s), (%s), (%s))""", (info[0], info[1], info[2], info[3], info[4], info[5], info[6], info[7], info[8], info[9]))
            conn.commit()
    
    connectionClose(conn)
    return

def postgreUpdate(choise, info):
    conn = connectionOpen()
    cur = conn.cursor()
    #updating postgres

    if choise == 2:
        #Product
        query = """SELECT * FROM product WHERE "Product_ID" = %s"""
        cur.execute(query, (info[0],))
            
        records = cur.fetchall()
                        
        if len(records) == 0:
            print("Product with this ID doesn't exist")
        else:
            query = """UPDATE product SET "Product_Name" = (%s), "Product_Category" = (%s), "Product_Subcategory" = (%s) WHERE "Product_ID" = (%s)"""

            cur.execute(query, (info[1], info[2], info[3], info[0]))

    elif choise == 4:
        #order

        query = """SELECT * FROM "orderInfo" WHERE "Order_ID" = %s AND "Product_ID" = %s"""
        cur.execute(query, (info[0], info[9]))

        records = cur.fetchall()
        
        if len(records) == 0:
            print("Order with this ID and product doesn't exist")
        else:
            query = """UPDATE "orderInfo" SET "Unit_Price" = (%s), "Discount_Percentage" = (%s), "Sales_Amount" = (%s), "Cost_Amount" = (%s), "Profit" = (%s), "Order_Year" = (%s), "Sales_Channel" = (%s), "Quantity" = (%s) WHERE "Order_ID" = (%s) AND "Product_ID" = (%s)"""
            cur.execute(query, (info[1], info[2], info[3], info[4], info[5], info[6], info[7], info[8], info[0], info[9]))

    conn.commit()
    connectionClose(conn)
    return

def postgreDelete(choise, ID1, ID2):

    conn = connectionOpen()
    cur = conn.cursor()

    if choise == 3:
        #product
        query = """DELETE FROM product WHERE "Product_ID" = (%s)"""
        cur.execute(query, (ID1,))

    elif choise == 5:
        #order
        query = """DELETE FROM "orderInfo" WHERE "Product_ID" = (%s) AND "Order_ID" = (%s)"""
        cur.execute(query, (ID1, ID2))

    conn.commit()
    connectionClose(conn)

    return '''

def createTables():
    #followed the high level datamodel from part 1 of the project (except changed role video_maker to content_maker which had been forgotten to be changed in the picture)
    #creating tables to postgres if they aren't there
    conn = connectionOpen()
    cur = conn.cursor()

    #Created with ChatGPT but the code is slightly changed -> Changed further for the course project

    # Credentials kept apart from public content
    cur.execute("CREATE SCHEMA IF NOT EXISTS credentials")
    cur.execute("CREATE SCHEMA if NOT EXISTS content")

    #Users
    cur.execute("""
    CREATE TABLE IF NOT EXISTS content.users (
        "user_id" SERIAL PRIMARY KEY,
        "username" TEXT UNIQUE NOT NULL,
        "role" TEXT NOT NULL CHECK( role IN ('watcher','content_maker','admin')),
        "can_comment" BOOLEAN NOT NULL DEFAULT TRUE,
        "is_banned" BOOLEAN NOT NULL DEFAULT FALSE
    )
    """)

    # user credentials
    #If user is deleted from content.users the the auth row that is connected to them is deleted too
    cur.execute("""
    CREATE TABLE IF NOT EXISTS credentials.auth (
        "user_id" INT PRIMARY KEY REFERENCES content.users(user_id) ON DELETE CASCADE,
        "username" TEXT UNIQUE NOT NULL ,
        "password_hash" TEXT NOT NULL
    )
    """)
    #Pictures
    #Zapihra could we use picture_id = MongoDB from PictureFile?
    cur.execute("""
    CREATE TABLE IF NOT EXISTS content.pictures(
        "picture_id" TEXT PRIMARY KEY,
        "owner_id" INT NOT NULL REFERENCES content.users(user_id) ON DELETE CASCADE,
        "title" TEXT NOT NULL,
        "is_private" BOOLEAN NOT NULL DEFAULT FALSE,
        "clicks" INT NOT NULL DEFAULT 0
    )
    """)

    #tag info
    cur.execute("""
    CREATE TABLE IF NOT EXISTS content.tags(
        "tag_id" SERIAL PRIMARY KEY,
        "tag_name" TEXT UNIQUE NOT NULL
    )
    """)

    #comments for pictures
    cur.execute("""
    CREATE TABLE IF NOT EXISTS content.comments(
        "comment_id" SERIAL,
        "picture_id" TEXT NOT NULL REFERENCES content.pictures(picture_id) ON DELETE CASCADE,
        "user_id" INT NOT NULL REFERENCES content.users(user_id) ON DELETE CASCADE,
        "comment" TEXT NOT NULL,
        "is_hidden" BOOLEAN NOT NULL DEFAULT FALSE
    )
    """)


    conn.commit()

    #####
    #####
    cur.close()
    connectionClose(conn)




