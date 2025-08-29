from fastapi import FastAPI,HTTPException
import json
from fastapi.responses import JSONResponse
from pydantic import BaseModel,Field
from typing import Optional
import os


# --- Pydantic model with validation ---
class Note(BaseModel):
    id: int = Field(..., gt=0, description="Unique ID, must be a positive integer")
    author: str = Field(..., min_length=1, max_length=50, description="Name of the author")
    content: str = Field(..., min_length=1, description="Content cannot be empty")
    
class NoteUpdate(BaseModel):
    author: Optional[str] = None
    content: Optional[str] = None


app=FastAPI()


def load_data():
    with open("data.json","r",encoding="utf-8") as f:
        data=json.load(f)
        return data
    
def save_data(data):
    with open("data.json","w",encoding="utf-8") as f:
        json.dump(data,f)


@app.get("/")
def home():
    return("Welcome to FastAPI Tutorial")



# api to get all notes
@app.get("/notes")
def get_all_notes():
    return load_data()


# api endpoint to get notes by user id
@app.get("/notes/{id}")
def get_by_id(id:int):
    # check if id is present in the json file or not
    data=load_data()
    for ele in data:
        if ele["id"]==id:
            return ele
    
    return HTTPException(status_code='404', detail=f"Note with {id} not found") 
    

# api endpoint to create new notes
@app.post("/create_new")
def create_new_post(note:Note):
    data=load_data()
    for ele in data:
        if ele["id"] == note.id:
            raise HTTPException(status_code='400', detail=f"Note with id {note.id} already exist")
    data.append(note.model_dump())
    save_data(data)
    # return {"message": "Note created successfully", "note": note}
    return JSONResponse(status_code=201,content={'message':'patient created successfully'})



# api endpoint to update notes by user id
# @app.put("/update/{id}")
# def update_note(id:int, note_update:NoteUpdate):
#     data=load_data()

#     for ele in data:
#         if ele["id"] == id:
#             ele["author"]=note_update.author
#             ele["content"]=note_update.content
#             save_data(data)
#             return {"message": f"Note with id {id} updated successfully", "note": ele}

#     raise HTTPException(status_code=404, detail=f"Note with id {id} not found")
@app.put("/update/{id}")
def update_note(id: int, note_update: NoteUpdate):
    data = load_data()

    for ele in data:
        if ele["id"] == id:
            if note_update.author is not None:
                ele["author"] = note_update.author
            if note_update.content is not None:
                ele["content"] = note_update.content
            save_data(data)
            return {
                "message": f"Note with id {id} updated successfully",
                "note": ele
            }

    raise HTTPException(status_code=404, detail=f"Note with id {id} not found")




# api endpoint to delete note by user id
@app.delete("/delete_note/{id}")
def delete_note(id:int):
    data=load_data()
    note_to_delete=None
    for ele in data:
        if ele["id"]==id:
         note_to_delete=ele
         break
    if note_to_delete  is None:
        raise HTTPException(status_code=404,detail=f"Note with id {id} is not found")
    
    data.remove(note_to_delete)
    save_data(data)

    return {"message": f"Note with id {id} deleted successfully"}
    