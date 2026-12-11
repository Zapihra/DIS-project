# DIS-assignment-4
University work for data intensive systems

### Heads up
- there is no error hadling (was in a hurry)
- there are no primary or secodary keys, just IDs that basically link things to each other
- data is shown planely as it was gotten from the database
- **AI has been used in the making of this code**
    - snippets used straight from ChatGPT are shown in the code by using text blocks in the beginning and in the end of code snippet 
        - the use was in csv file reader and table creation for postgres
    - GitHub Copilot (free version) was used in Inline Suggestions as long as I had credits, so not the whole assignment

### Dependencies
- psycopg2
- pymongo

### Initial
- use venv and download dependencies with pip
- mongodb server has to be downloaded to the device
    1. add folders 27018 and 27019 to MongoDB/server/version folder
    2. in windows use PowerShell Administrator to start the two servers for replication
        - type `mongod --dbpath ../27018 --port 27018 --replSet rs0` for both servers and changing port number to 27019 in the **version\bin** folder
    3. start server by typing `mongosh --port 27019` or 27018 to another PowerShell Administrator, 
    4.  write `rs.initiate({_id: "rs0", version:1, members: [ {_id:0, host: "localhost:27019"}, {_id: 1, host:"localhost:27018"}]})` to mongosh 
    5. use rs.status() to se which port is primary and then move to that port by using the script in third part
    6. in mongosh `use DIS`
    7. `db.createCollection("StoreData")`
    8. ` db.runCommand ( { collMod: "StoreData", changeStreamPreAndPostImages: { enabled: true } } )`
    9. the server should now be ready
- postgreSql creates the tables automatically when front.py is run
- remember to change postgre user and password in postgresConnect.py file
- start venv by using venv/scripts/activate
- start replication.py in venv terminal
- start front.py in venv terminal      

### Database structure
Customer, Store and transactionInfo is in mongodb database
product, orderInfo and transactionInfo is in postgreSql database

##### **Customer**
Header             |     value
------------------ | ----------  
Transaction_ID     |     text
Order_ID           |     text
Customer_ID        |     text
Customer_Name      |     text
Customer_Age       |     int
Customer_Gender    |     text
Customer_Segment   |     text
Order_Date         |     date
Order_Time         |     time

##### **Store**
Header             |     value
------------------ | ---------- 
Store_ID           |     text
Store_Name         |     text
Country            |     text
Region             |     text
City               |     text

##### **product**
Header              |     value
------------------  | ---------- 
Product_ID          |    text
Product_Name        |    text
Product_Category    |    text
Product_Subcategory |    text

##### **orderInfo**
Header              |     value
------------------  | ---------- 
Order_ID            |    text
Product_ID          |    text
Unit_Price          |    float
Discount_Percentage |    float
Sales_Amount        |    float
Cost_Amount         |    float
Profit              |    float
Order_Year          |    int
Sales_Channel       |    text
Quantity            |    int

##### **transactionInfo**
Header              |     value
------------------  | ---------- 
Transaction_ID      |    text
Store_ID            |    text
Product_ID          |    text
Payment_Method      |    text
Order_Status        |    text
Shipping_Method     |    text
Delivery_Days       |    float
Return_Flag         |    text
Return_Reason       |    text
Sales_Representative |   text
Promotion_Code       |   text
Customer_Rating      |   float
Inventory_Level      |   float