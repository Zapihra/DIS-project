import backend.postgresConnect as postgre

from pymongo import MongoClient

#based on AI suggestion on replication, but not copied as is

def replication():
    #connecting to mongodb that is replicated to be able to use col.watch()
    #this needs to be working in the background when using the front of assignment
    uri = "mongodb://localhost:27018/,localhost:27019?replicaSet=rs0"
    mongoConn  = MongoClient(uri)
    db = mongoConn["DIS"]
    col = db["StoreData"]

    #postgreConnection created
    postgreConn = postgre.connectionOpen()
    pgCursor = postgreConn.cursor()

    pipeline = [#finding out what is done to mongodb file
    {"$match": {"operationType": {"$in": ["insert", "update", "delete"]}}}]

    with col.watch(pipeline, full_document='updateLookup', full_document_before_change= 'required') as stream:
        for change in stream: 
            #folloing the changes on mongodb and acting when it changes
            
            operationType = change.get("operationType")
            doc = change.get("fullDocument", {})  #getting the new document
            
            if operationType == "insert": #when new transaction insert is noticed
                updateCheck = doc.get("Product_ID")

                if updateCheck is not None:
                    print("insert " + updateCheck)

                    c_rating = doc["Customer_Rating"] #changing formatting on string 
                    inventory = doc["Inventory_Level"]
                    if c_rating == '':
                        c_rating = 0.0
                    if inventory == '':
                        inventory = 0.0                    

                    #inserting new, No need for checks if transaction is found as it was already checked before added to mongodb
                    pgCursor.execute("""INSERT INTO "transactionInfo" ("Payment_Method", "Order_Status", "Shipping_Method", \
                        "Delivery_Days", "Return_Flag", "Return_Reason", "Sales_Representative", "Promotion_Code", \
                            "Customer_Rating", "Inventory_Level", "Transaction_ID", "Store_ID", "Product_ID") \
                                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    (doc["Payment_Method"], doc["Order_Status"], doc["Shipping_Method"], float(doc["Delivery_Days"]), \
                     doc["Return_Flag"], doc["Return_Reason"], doc["Sales_Representative"], doc["Promotion_Code"], \
                     c_rating, inventory, doc["Transaction_ID"],doc["Store_ID"], \
                     doc["Product_ID"]))

            elif operationType == "update": #new addition to transaction

                updateCheck = doc.get("Product_ID")                

                if updateCheck is not None:
                    print("update " + updateCheck)
                    #copying the latest update to transaction in postgres from mongodb
                    query =  """UPDATE "transactionInfo" SET "Payment_Method"= (%s), "Order_Status"= (%s), "Shipping_Method"= (%s), \
                        "Delivery_Days"= (%s), "Return_Flag"= (%s), "Return_Reason"= (%s), "Sales_Representative"= (%s), "Promotion_Code"= (%s), \
                            "Customer_Rating"= (%s), "Inventory_Level"= (%s) WHERE "Transaction_ID"= (%s) AND "Product_ID"= (%s) """

                    c_rating = doc["Customer_Rating"] #changing formatting on string cases
                    inventory = doc["Inventory_Level"]
                    if c_rating == '':
                        c_rating = 0.0
                    if inventory == '':
                        inventory = 0.0

                    pgCursor.execute(query,((doc["Payment_Method"], doc["Order_Status"], doc["Shipping_Method"], float(doc["Delivery_Days"]), \
                                         doc["Return_Flag"], doc["Return_Reason"], doc["Sales_Representative"], doc["Promotion_Code"], \
                                         c_rating, inventory, doc["Transaction_ID"], \
                                         doc["Product_ID"])))
                    
            elif operationType == "delete":
                preImage = change.get("fullDocumentBeforeChange", {}) #the reason to enable images, needing documentation just before deletion of transaction to know
                #what transaction needs to be deleted
                
                productId = preImage.get("Product_ID")
                
                if preImage and productId: #deleting the transaction
                    print("delete " + productId)
                    query = """DELETE FROM "transactionInfo" WHERE "Product_ID" = (%s) AND "Transaction_ID" = (%s)"""
                    pgCursor.execute(query, (productId, preImage.get("Transaction_ID")))
                
            postgreConn.commit()

    mongoConn.close()
    postgre.connectionClose(postgreConn)

replication()