import postgresConnect as postgre
import mongodbConnect as mongo
import csv
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

#For React app (localhost:3000) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

#bodies for requests
class newComment(BaseModel):
    user_id: int
    text:str

class FlagValue(BaseModel):
    value: bool

@app.get("/")
def read_root():
    return {"Hello": "World"}

#Mongo
#based on picture_id the picture is fetched from mongodb and returned
@app.get("/picture/{id}")
def read_picture(id: str):
    picture = mongo.mongodbReadPicture(id)

    return Response (
        content = picture["data"],
        media_type = picture["content_type"]
    )

#adding picture to mongodb with picture_id from the path variable
@app.post("/uploadpicture/{id}")
async def write_picture(id:str, file: UploadFile = File(...)):
    
    mongo.mongodbWritePicture(file, id)
    return {"msg": "Success"}


#Postgre
#All pictures or search by title or tag
@app.get("/pictures")
def pictures(q: str="", by: str ="title", role: str = "watcher"):
    if q == "":
        return postgre.getAllPictures(role)
    return postgre.searchPictures(q, by, role)

#Picture page
@app.get("/pictures/{picture_id}")
def picture(picture_id: str, role: str = "watcher"):
    pictu = postgre.getPicture(picture_id, role)
    if pictu is None:
        raise HTTPException(status_code=404, detail = "Picture not found")
    return pictu

#Get picture's comments
@app.get("/pictures/{picture_id}/comments")
def comments(picture_id:str, role: str ="watcher"):
    return postgre.getComments(picture_id, role)

#Add comment to picture
@app.post("/pictures/{picture_id}/comments")
def addComment(picture_id:str, body: newComment):
    ok, result = postgre.addComment(body.user_id, picture_id, body.text)
    if not ok:
        raise HTTPException(status_code=403, detail=result)
    return {"comment_id": result}

#Delete comment
@app.delete("/comments/{comment_id}")
def deleteComment(comment_id: int, user_id: int):
    ok, result = postgre.deletComment(comment_id, user_id)
    if not ok:
        status = 404 if result == "Comment not found" else 403
        raise HTTPException(status_code=status, detail=result)
    return {"deleted": result}

#For admin
#Get users
@app.get("/admin/users")
def adimnUsers(q: str = ""):
    return postgre.searchUsers(q)

#Get user info
@app.get("/user/{user_id}/login")
def getUserInfo(user_id:int):
    u = postgre.getUser(user_id)
    if u is None:
        raise HTTPException(status_code=404, detail="User not found")
    if u["is_banned"]:
        raise HTTPException(status_code=403, detail="This user is banned")
    return u

#Disable and enable commenting
@app.patch("/admin/users/{user_id}/can_comment")
def adminCanComment(user_id: int, body: FlagValue):
    if not postgre.setCanComment(user_id, body.value):
        raise HTTPException(status_code = 404, detail = "User not found")
    return {"user_id":user_id, "can_comment": body.value}

#Ban and unban user
@app.patch("/admin/users/{user_id}/banned")
def adminBan(user_id: int, body: FlagValue):
    if not postgre.setBanned(user_id, body.value):
        raise HTTPException(status_code = 404, detail = "User not found")
    return {"user_id":user_id, "is_banned": body.value}

#Set picture pirvate an unprivate
@app.patch("/admin/pictures/{picture_id}/private")
def adminPrivate(picture_id: str, body: FlagValue):
    if not postgre.setPrivate(picture_id, body.value):
        raise HTTPException(status_code = 404, detail = "Picture not found")
    return {"picture_id":picture_id, "is_private": body.value}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend:app", host="localhost", port=8000, reload = True)

"""def main():
    
    loop = True

    postgre.createTables()

    while(loop == True):
        print("What do you want to do?")
        print("1) Search databases")
        print("2) Write to database")
        print("3) Modify data in database")
        print("4) Delete data in database")
        print("0) exit")
        print("please give the number: ")

        choise = int(input())

        if (choise == 0):
           print("Thanks for using")
           loop = False 

        elif (choise == 1):
            print("1) Both") 
            print("2) MongoDB (Customer data, Store data and Transaction data)")
            print("3) PostgreSQL (Product data, Order data and Transaction data)")

            print("Which database do you want to read from? ")

            choise2 = int(input())
                       

            if (choise2 == 1):
                #searching from both databases with any header

                print("What do you want to search for? ")
                print("Transaction_ID, Order_ID, Customer_ID, Customer_Name	\n \
Customer_Age, Customer_Gender, Customer_Segment, Order_Date \n \
Order_Time, Sales_Channel, Store_ID, Store_Name, Country, Region \n \
City, Product_ID, Product_Name, Product_Category, Product_Subcategory \n \
Quantity, Unit_Price, Discount_Percentage, Sales_Amount, Cost_Amount, \n \
Profit, Payment_Method, Order_Status, Shipping_Method, Delivery_Days \n \
Return_Flag, Return_Reason, Sales_Representative, Promotion_Code, \n \
Customer_Rating, Inventory_Level, Order_Year")
                
                searchInfo = input("Give header name: ")
                searchValue = input("Give search value: ")

                print("Searching and printing in both databases for " + searchInfo + " with value " + searchValue)
                postgre.postgeReadWide(searchInfo, searchValue)
                mongo.mongodbReadWide(searchInfo, searchValue)

            elif (choise2 == 2):  
                # searching from mongodb database for customer, store or transaction info
                print("If you do not want to search, just press enter") 
                customerInfo = input("Give customer name or customer id: ")
                storeInfo = input("Give store name or store id: ")
                transactionInfo = input("Give transaction id: ")   

                mongo.mongodbRead(customerInfo, storeInfo, transactionInfo)

            elif (choise2 == 3):
                # searching from postgres for product, order or transaction
                print("If you do not want to search, just press enter")
                productInfo = input("Give product name or product id: ")
                orderInfo = input("Give order id: ")
                transactionInfo = input("Give transaction id: ")

                postgre.postgreRead(productInfo, orderInfo, transactionInfo)


        elif(choise == 2):
            print("1) Add Customer")
            print("2) Add Store")
            print("3) Add Product")
            print("4) Add Transaction")
            print("5) Add Order")
            print("6) Read from file and add to database")

            choise2 = int(input("What do you want to add? "))

            if (choise2 == 1):
                #adding customer
                order_id = input("Order_ID:")
                customer_id = input("Customer_ID: ")
                customer_name = input("Customer_Name: ")
                customer_age = int(input("Customer_Age: "))
                customer_gender = input("Customer_Gender: ")
                customer_segment = input("Customer_Segment: ")
                order_date = input("Order_Date: ")
                order_time = input("Order_Time: ")
                transaction_id = input("Transaction_ID: ")

                mongo.mongodbWrite(choise2,[order_id, customer_id, customer_name, customer_age, customer_gender, customer_segment, order_date, order_time, transaction_id])

            elif (choise2 == 2):
                #adding store
                store_ID = input("Store_ID: ")
                store_Name = input("Store_Name: ")
                country = input("Country: ")
                region = input("Region: ")
                city = input("City: ")

                mongo.mongodbWrite(choise2, [store_ID, store_Name, country, region, city])

            elif (choise2 == 3):
                #adding product
                product_ID = input("Product_ID: ")
                product_Name = input("Product_Name: ")
                product_Category = input("Product_Category: ")
                product_Subcategory = input("Product_Subcategory: ")

                postgre.postgreWrite(choise2, [product_ID, product_Name, product_Category, product_Subcategory])

            elif (choise2 == 4):
                #adding transaction
                transaction_ID = input("Transaction_ID: ")
                store_ID = input("Store_ID: ")
                product_ID = input("Product_ID: ")
                payment_Method = input("Payment_Method: ")
                order_Status = input("Order_Status: ")
                shipping_Method = input("Shipping_Method: ")
                delivery_Days = float(input("Delivery_Days: "))
                return_Flag = input("Return_Flag: ")
                return_Reason = input("Return_Reason: ")
                sales_Representative = input("Sales_Representative: ")
                promotion_Code = input("Promotion_Code: ")
                customer_Rating = float(input("Customer_Rating: "))
                inventory_Level = int(input("Inventory_Level: "))
                
                mongo.mongodbWrite(choise2, [transaction_ID, store_ID, product_ID, payment_Method, order_Status, \
                                             shipping_Method, delivery_Days, return_Flag, return_Reason, sales_Representative, promotion_Code, customer_Rating, inventory_Level])

            elif (choise2 == 5):
                #adding order
                order_ID = input("Order_ID:")
                product_ID = input("Product_ID: ")
                unit_Price = float(input("Unit_Price: "))
                discount_Percentage = float(input("Discount_Percentage: "))
                sales_Amount = float(input("Sales_Amount: "))
                cost_Amount = float(input("Cost_Amount: "))
                profit = float(input("Profit: "))
                order_Year = int(input("Order_Year: "))
                sales_Channel = input("Sales_Channel: ")
                quantity = int(input("Quantity: "))

                postgre.postgreWrite(choise2, [order_ID,unit_Price,discount_Percentage,sales_Amount,cost_Amount,profit, order_Year, sales_Channel, quantity, product_ID])
            
            elif (choise2 == 6):
                # read from csv file and adding the data to the databases
                newFile = input("Give csv file name with its location: ")

                #####
                #####
                #generated with ChatGPT
                
                with open(newFile, "r", newline="", encoding="utf-8") as file:
                    reader = csv.DictReader(file)
                    i = 0   #if wanted the limiter can be added by deleting the commenting on i variables
                    for row in reader:
                
                #####
                #####
                        i = i + 1

                        #add customer
                        mongo.mongodbWrite(1, [row["Order_ID"], row["Customer_ID"], row["Customer_Name"], row["Customer_Age"], \
                                               row["Customer_Gender"], row["Customer_Segment"], row["Order_Date"], row["Order_Time"], row["Transaction_ID"]])

                        #add store
                        mongo.mongodbWrite(2, [row["Store_ID"], row["Store_Name"], row["Country"], row["Region"], row["City"]])

                        #add product
                        postgre.postgreWrite(3, [row["Product_ID"], row["Product_Name"], row["Product_Category"], row["Product_Subcategory"]])

                        #add transaction
                        mongo.mongodbWrite(4, [row["Transaction_ID"], row["Store_ID"], row["Product_ID"], row["Payment_Method"], row["Order_Status"], \
                                               row["Shipping_Method"], row["Delivery_Days"], row["Return_Flag"], row["Return_Reason"], row["Sales_Representative"], \
                                                row["Promotion_Code"], row["Customer_Rating"], row["Inventory_Level"]])

                        #add order
                        postgre.postgreWrite(5, [row["Order_ID"], row["Unit_Price"], row["Discount_Percentage"], row["Sales_Amount"], row["Cost_Amount"], \
                                                 row["Profit"], row["Order_Year"], row["Sales_Channel"], row["Quantity"], row["Product_ID"]])


                        if i == 100:
                            break
            

        elif(choise == 3):
            print("What do you want to modify?")
            print("1) Customer")
            print("2) Product")
            print("3) Store")
            print("4) Order")
            print("5) Transaction")

            choise2 = int(input())

            if (choise2 == 1):
                #modify customer
                customer_ID = input("What is the customers ID you want to modify? ")

                print("1) Add new Transaction_ID, Order_ID, Order_Date and Order_Time to customer")
                print("2) Modify customer data (name, age, gender, segment)")

                choise3 = int(input("What do you want to do? "))

                if (choise3 == 1):
                    #adding multiple orders and transactions to a customer
                    transaction_ID = input("New Transaction_ID: ")
                    order_ID = input("New Order_ID: ")
                    order_Date = input("New Order_Date: ")
                    order_Time = input("New Order_Time: ")

                    mongo.mongodbUpdate(choise2, choise3, [customer_ID, transaction_ID, order_ID, order_Date, order_Time])

                elif (choise3 == 2):
                    #changing customer information
                    new_customer_name = input("New Customer_Name: ")
                    new_customer_age = int(input("New Customer_Age: "))
                    new_customer_gender = input("New Customer_Gender: ")
                    new_customer_segment = input("New Customer_Segment: ")

                    mongo.mongodbUpdate(choise2, choise3, [customer_ID, new_customer_name, new_customer_age, new_customer_gender, new_customer_segment])
                

            elif (choise2 == 2):

                #updating product
                product_ID = input("What is the Product ID you want to modify?")
                product_Name = input("New Product_Name: ")
                product_Category = input("New Product_Category: ")
                product_Subcategory = input("New Product_Subcategory")

                postgre.postgreUpdate(choise2, [product_ID, product_Name, product_Category, product_Subcategory])

            elif (choise2 == 3):

                #updating store
                store_ID = input("Store_ID: ")
                store_Name = input("Store_Name: ")
                country = input("Country: ")
                region = input("Region: ")
                city = input("City: ")                
                
                mongo.mongodbUpdate(choise2, None, [store_ID, store_Name, country, region, city])

            elif (choise2 == 4):

                #updating orderInfo
                order_ID = input("What is the Order_ID you want to modify: ")
                product_ID = input("What is the Product_ID you want to modify: ")
                unit_Price = float(input("Unit_Price: "))
                discount_Percentage = float(input("Discount_Percentage: "))
                sales_Amount = float(input("Sales_Amount: "))
                cost_Amount = float(input("Cost_Amount: "))
                profit = float(input("Profit: "))
                order_Year = int(input("Order_Year: "))
                sales_Channel = input("Sales_Channel: ")
                quantity = input("New Quantity: ")

                postgre.postgreUpdate(choise2, [order_ID,unit_Price,discount_Percentage,sales_Amount,cost_Amount,profit, order_Year, sales_Channel, quantity, product_ID])

            elif (choise2 == 5):

                #updating transaction
                transaction_ID = input("Give the wanted Transaction_ID: ")
                product_ID = input("Give the wanted Product_ID")
                print("1) Change order_status, shipping method, delivery days, return flag and return reason")
                print("2) Change payment method, sales representative, promotion code, customer rating and inventory level")

                choise3 = int(input("What do you want to change? "))
                
                if choise3 == 1:
                    #more likely to be changed in transaction
                    order_Status = input("Order_Status: ")
                    shipping_Method = input("Shipping_Method: ")
                    delivery_Days = float(input("Delivery_Days: "))
                    return_Flag = input("Return_Flag: ")
                    return_Reason = input("Return_Reason: ")

                    mongo.mongodbUpdate(choise2, choise3, [transaction_ID, product_ID, order_Status, shipping_Method, delivery_Days, return_Flag, return_Reason])

                elif choise3 == 2:
                    #more rare to be changed after purchase
                    payment_Method = input("Payment_Method: ")
                    sales_Representative = input("Sales_Representative: ")
                    promotion_Code = input("Promotion_Code: ")
                    customer_Rating = int(input("Customer_Rating: "))
                    inventory_Level = int(input("Inventory_Level: "))

                    mongo.mongodbUpdate(choise2, choise3, [transaction_ID, product_ID, payment_Method, sales_Representative, promotion_Code, customer_Rating, inventory_Level])

        elif (choise == 4):

            print("1) Delete Customer")
            print("2) Delete Store")
            print("3) Delete Product")
            print("4) Delete Transaction")
            print("5) Delete Order")

            choise2 = int(input("What do you want to do? "))

            if choise2 == 1:
                #delete customer
                customer_ID = input("Give customer ID: ")

                mongo.mongodbDelete(choise2, customer_ID, None)

            elif choise2 == 2:
                #delete store
                store_ID = input("Give store ID: ")

                mongo.mongodbDelete(choise2, store_ID, None)

            elif choise2 == 3:
                #delete product
                product_ID = input("Give product_ID: ")

                postgre.postgreDelete(choise2, product_ID, None)

            elif choise2 == 4:
                #delete transaction
                transaction_ID = input("Give transaction_ID: ")
                product_ID = input("Give product_ID: ")

                mongo.mongodbDelete(choise2, transaction_ID, product_ID)

            elif choise2 == 5:
                #delete order
                order_ID = input("Give order_ID: ")
                product_ID = input("Give product_ID: ")

                postgre.postgreDelete(choise2, product_ID, order_ID)
main()
 """
