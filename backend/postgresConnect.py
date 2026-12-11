import psycopg2
import sys

def connectionOpen():
    #opening connection to postgres
    conn_string = "host='localhost' dbname='SalesData' user='postgres' password='Admin'"

    try:
        conn = psycopg2.connect(conn_string)

        return conn

    except Exception as e:
        raise Exception(e)    

def connectionClose(conn):
    # closing connection
    conn.close()
    return       

def postgreRead(productInfo, orderInfo, transactionInfo):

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

    return

def createTables():
    #creating tables to postgres if they aren't there
    conn = connectionOpen()
    cur = conn.cursor()

    #####
    #####

    #Created with ChatGPT but the code is slightly changed

    cur.execute("""
    CREATE TABLE IF NOT EXISTS product (
    "Product_ID" TEXT,
    "Product_Name" TEXT,
    "Product_Category" TEXT,
    "Product_Subcategory" TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS "orderInfo" (
    "Order_ID" TEXT,
    "Product_ID" TEXT,
    "Unit_Price" NUMERIC,
    "Discount_Percentage" NUMERIC,
    "Sales_Amount" NUMERIC,
    "Cost_Amount" NUMERIC,
    "Profit" NUMERIC,
    "Order_Year" INTEGER,
    "Sales_Channel" TEXT,
    "Quantity" INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS "transactionInfo" (
    "Transaction_ID" TEXT,
    "Store_ID" TEXT,
    "Product_ID" TEXT,
    "Payment_Method" TEXT,
    "Order_Status" TEXT,
    "Shipping_Method" TEXT,
    "Delivery_Days" NUMERIC,
    "Return_Flag" TEXT,
    "Return_Reason" TEXT,
    "Sales_Representative" TEXT,
    "Promotion_Code" TEXT,
    "Customer_Rating" NUMERIC,
    "Inventory_Level" NUMERIC
    )
    """)

    conn.commit()

    #####
    #####
    cur.close()
    connectionClose(conn)




