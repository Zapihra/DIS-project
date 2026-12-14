from pymongo import MongoClient
from bson.binary import Binary

def openConnection():
    #opening connection to replication mongodb database
    try: 
        uri = "mongodb://localhost:27018/,localhost:27019?replicaSet=rs0"
        client  = MongoClient(uri)
        
        return client

    except Exception as e:
        raise Exception(e)

def closeConnection(conn):
    #closing connection
    conn.close()

def mongodbWritePicture():
    conn = openConnection()
    db = conn["Project"]
    col = db["PetStagram"]

    with open("./Ahsoka.jpeg", "rb") as picture:
        picture_data = picture.read()

    col.insert_one({
        "picture_id": "1939119fc0a5930b19526d17",
        "original": True,
        "content_type": "image/jpeg",
        "data": Binary(picture_data)
    })
    
    closeConnection(conn)
    return

#fetching picture through picture_id
def mongodbReadPicture(id):
    conn = openConnection()
    db = conn["Project"]
    col = db["PetStagram"]

    picture = col.find_one({"picture_id": id})

    closeConnection(conn)
    return picture

"""def mongodbRead(customerInfo, storeInfo, transactionInfo):
    conn = openConnection()
    db = conn["DIS"]
    col = db["StoreData"]
    #finding out what is wanted to search
    if customerInfo != "":
        #customer search
        idCheck = customerInfo.split("C")
        if idCheck[1].isdigit():
            res = list(col.find({"Customer_ID": customerInfo}))
        else:
            res = list(col.find({"Customer_Name": customerInfo}))

    elif storeInfo != "":
        #store search
        idCheck = storeInfo.split("-")
        if idCheck[0].isupper() and idCheck[1].isdigit():
            res = list(col.find({"Store_ID": storeInfo, "Store_Name": { "$regex": ".*" }}))

        else:
            res = list(col.find({"Store_Name": storeInfo}))
    else:
        #transaction search
        res = list(col.find({"Transaction_ID": transactionInfo}))

    #checking if any data was found and printing it if there was
    numCheck = len(res)
    if  numCheck > 0:
        for blob in res:
            print(blob)
    else:
        print("No data")
    
    closeConnection(conn)

def mongodbReadWide(searchInfo, searchValue):
    conn = openConnection()
    db = conn["DIS"]
    col = db["StoreData"]

    listOfHeaders = [ #all the possible headers that can be found in StoreData
    "Transaction_ID", "Order_ID", "Customer_ID", "Customer_Name",
    "Customer_Age", "Customer_Gender", "Customer_Segment", "Order_Date",
    "Order_Time", "Store_ID", "Store_Name", "Country", "Region",
    "City", "Product_ID", "Payment_Method", "Order_Status", "Shipping_Method", "Delivery_Days",
    "Return_Flag", "Return_Reason", "Sales_Representative", "Promotion_Code",
    "Customer_Rating", "Inventory_Level"]

    listOfIntegerHeaders = ["Customer_Age", "Delivery_Days", "Inventory_Level"]

    if searchInfo in listOfHeaders: #finding out if value is string, integer or float
        if searchValue.isdigit() and searchInfo in listOfIntegerHeaders:
            searchValue = int(searchValue)
        elif searchValue.isdigit():
            searchValue = float(searchValue)

        res = list(col.find({searchInfo: searchValue}))

        numCheck = len(res)
        if  numCheck > 0:
            for blob in res:
                print(blob)
    else:
        print("No data in MongoDB")
    
    closeConnection(conn)

def mongodbWrite(choise, info):
    conn = openConnection()
    db = conn["DIS"]
    col = db["StoreData"]

    if choise == 1:
        #adding customer
        res = list(col.find({"Customer_ID": info[1]}))

        if len(res) > 0:
            print("Customer already exists in database, adding new transactions")
            mongodbUpdate(1,1,[info[1], info[8], info[0], info[6], info[7]])
            
        else:
            col.insert_one({"Transaction_ID": [info[8]],"Order_ID": [info[0]], "Customer_ID": info[1], "Customer_Name": info[2], "Customer_Age": info[3], "Customer_Gender": info[4], "Customer_Segment": info[5], "Order_Date": [info[6]], "Order_Time": [info[7]]})

    elif choise == 2:
        #adding store if it doesn't exist
        res = list(col.find({"Store_ID": info[0]}))
        if len(res) > 0:
            #print("Store already exists in database")
            pass
        else:
            col.insert_one({"Store_ID": info[0], "Store_Name": info[1], "Country": info[2], "Region": info[3], "City": info[4]})

    elif choise == 4:
        #adding transaction if it doesn't exist
        res = list(col.find({"Transaction_ID": info[0], "Payment_Method": { "$regex": ".*" }}))
        
        if len(res) > 0:
            print("Transaction already exists in database")
            #print("Modify transaction by using modify data")
        else:
            col.insert_one({"Transaction_ID": info[0], "Store_ID": info[1], "Product_ID": info[2], "Payment_Method": info[3], "Order_Status": info[4], "Shipping_Method": info[5], "Delivery_Days": info[6], "Return_Flag": info[7], "Return_Reason": info[8], "Sales_Representative": info[9], "Promotion_Code": info[10], "Customer_Rating": info[11], "Inventory_Level": info[12]})
    
    closeConnection(conn)
    return

def mongodbUpdate(table, choise, info):
    conn = openConnection()
    db = conn["DIS"]
    col = db["StoreData"]

    if table == 1:
        #customer
        if choise == 1:
            #adding new transaction and order
            col.update_one({"Customer_ID": info[0]}, {"$push": {"Transaction_ID": info[1], "Order_ID": info[2], "Order_Date": info[3], "Order_Time": info[4]}})

        elif choise == 2 : 
            #changing other info   
            col.update_one({"Customer_ID": info[0]}, {"$set": {"Customer_Name": info[1], "Customer_Age": info[2], "Customer_Gender": info[3], "Customer_Segment": info[4]}})

    elif table == 3:
        #store
        col.update_one({"Store_ID": info[0]}, {"$set": {"Store_Name": info[1], "Country": info[2], "Region": info[3], "City": info[4]}})
            
    elif table == 5:
        #transaction
        if choise == 1:
            col.update_one({"Transaction_ID": info[0], "Product_ID": info [1]}, {"$set": {"Order_Status": info[2], "Shipping_Method": info[3], "Delivery_Days": info[4], "Return_Flag": info[5], "Return_Reason": info[6]}})

        elif choise == 2:
            col.update_one({"Transaction_ID": info[0], "Product_ID": info [1]}, {"$set": {"Payment_Method": info[2], "Sales_Representative": info[3], "Promotion_Code": info[4], "Customer_Rating": info[5], "Inventory_Level": info[6]}})

    closeConnection(conn)
    return

def mongodbDelete(choise, ID1, ID2):
    conn = openConnection()
    db = conn["DIS"]
    col = db["StoreData"]

    if choise == 1:
        #customer
        col.delete_one({"Customer_ID": ID1})

    elif choise == 2:
        #store
        col.delete_one({"Store_ID": ID1})

    elif choise == 4:
        #transaction
        col.delete_one({"Transaction_ID": ID1, "Product_ID":ID2})

    closeConnection(conn)
    return"""

