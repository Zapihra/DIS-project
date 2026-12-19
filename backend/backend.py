import postgresConnect as postgre
import mongodbConnect as mongo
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

#prepping mongodb and postgres with data
@app.get("/")
def read_root():
    postgre.createTables()
    postgre.loadData()
    mongo.mongodbAddPicturesFromData()

#Mongo

#getting thirty pictures for homepage
@app.get("/picture/getHome")
def getThirtyPictures():
    return mongo.getThirtyPictures()
     

#based on picture_id the picture is fetched from mongodb and returned
@app.get("/picture/{id}")
def read_picture(id: str):
    if id == "undefined":
        return "noPicture"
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

#get picture_id of privated pictures
@app.get("/private")
def private():
    return postgre.getPictureStatus()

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

