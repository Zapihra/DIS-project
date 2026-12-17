from pymongo import MongoClient
from bson.binary import Binary
import os
import random
from os import listdir

def openConnection():
    #opening connection to replication mongodb database
    try: 
        uri = "mongodb://localhost:27018,localhost:27019/?replicaSet=rs0"
        client  = MongoClient(uri)
        
        return client

    except Exception as e:
        raise Exception(e)

def closeConnection(conn):
    #closing connection
    conn.close()

#adding picture
def mongodbWritePicture(file,id):
    conn = openConnection()
    db = conn["Project"]
    col = db["PetStagram"]

    col.insert_one({
        "picture_id": id,
        "original": True,
        "content_type": file.content_type,
        "data": file.file.read()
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

#adding pictures from petstagram data
def mongodbAddPicturesFromData():
    conn = openConnection()
    db = conn["Project"]
    col = db["PetStagram"]

    numb = col.count_documents({})
    if numb == 0:
        path = "../petstagram_data/pictures/"
        for pictures in os.listdir(path):
            with open(path + pictures, 'rb') as p:
                content = p.read()

                pic = pictures.split(".")
                col.insert_one({
                    "picture_id": pic[0],
                    "original": True,
                    "content_type": "image/jpeg",
                    "data": content
                })
    else: 
        print("Data already in database")
    
    closeConnection(conn)
    return

def getTwentyPictures():
    rand = ["a","b","c","d","e","f"]
    rad = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]
    returnList = []
    conn = openConnection()
    db = conn["Project"]
    col = db["PetStagram"]

    res = col.find({"picture_id": {"$regex": random.choice(rand) + ".*" + random.choice(rad) + ".*" + random.choice(rand)}}).limit(20)

    for picture in res:
        returnList.append(picture["picture_id"])
    
    conn.close()

    return returnList

"""def mongodbUpdate(table, choise, info):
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

