# DIS-project
University work for data intensive systems

### Heads up

- **AI has been used in the making of this code**
    - snippets used straight from ChatGPT are shown in the code by using text blocks in the beginning and in the end of code snippet 
        - the use was in table creation for postgres but modified for the final project
    - GitHub Copilot (free version) was used in Inline Suggestions as long as I had credits, so not the whole assignment
    - Claude AI (opus 5.5) was used to make data in petsagram folder. Code files were removed befor adding the mockup data. Prompt: "We are making a small and simple instagram like program for pets Make a csv file with data that can be used to populate these tables. The pictures are saved to MongoDB. There should be 2 admins, 15 content_makers and 60 watchers, 1-4 tags per picture and around 1500 comments" and SQLtables and conceptual diagram were added to the propt for referance. Later some of the sample data was changed to match the pictures better
    - ChatGPT and Mistral small 3.2 model have given suggestions about the code and how to handle errors. Multiple other sources through internet eg. stackOverflow have been used in addition to AI but no straight source has been used except when link given

### Dependencies
- psycopg2
- pymongo
- FastAPI append with pip "fastapi[standard]"

### Initial
- use venv/scripts/activate and then download dependencies with pip
- Mongodb has been used in the saving of pictures and it replicates itself
    - primary server is on localhost:27018
    - replica is on localhost:27019
- to get mongodb running go throuhg the next steps
    1. add folders 27018 and 27019 to MongoDB/server/version folder
    2. in windows use PowerShell Administrator to start the two servers for replication
        - type `mongod --dbpath ../27018 --port 27018 --replSet rs0` for both servers and changing port number to 27019 in the **version\bin** folder
    3. start server by typing `mongosh --port 27018` or 27019 to another PowerShell Administrator, 
    4.  write `rs.initiate({_id: "rs0", version:1, members: [ {_id:0, host: "localhost:27019"}, {_id: 1, host:"localhost:27018"}]})` to mongosh 
    5. use rs.status() to se which port is primary and then move to that port by using the script in third step

- start postgreSql
in venv
- start backend in backend folder by using `fastapi dev backend.py`
- start frontend in frontend folder by using `npm start`
- data from petstagram_data can be updated to the databases by going to localhost:8000/ (this is where the back end is running)
- frontend will open to localhost:3000/ that will direct to login

### Schema of data
Everyting except pictureFile is in PostgreSql
![Data schema](./readmePictures/Schema.png)