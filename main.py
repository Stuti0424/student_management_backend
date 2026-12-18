from fastapi import FastAPI, HTTPException
import psycopg2
from pydantic import BaseModel

app = FastAPI()

connection = psycopg2.connect(
    host = 'localhost',
    port = '5432',
    database = 'postgres',
    user = 'postgres',
    password = 'postgres'
)

class Student(BaseModel):
    id : int
    name: str
    course: str
    

# get all students
@app.get('/students')
def get_all_students():
    cursor = connection.cursor()
    cursor.execute('SELECT * FROM students')
    rows = cursor.fetchall()
    print(rows)  #[(102, 'Elon', 'React'), (101, 'Steve Jobs', 'AI')]
    result = []
    for row in rows:   
        result.append({
            'id': row[0],
            'name' : row[1],
            'course' : row[2]
        })
    cursor.close()
    
    return result     

#get single student    
@app.get('/students/{id}')
def get_single_student(id):
    try:
        cursor = connection.cursor()
        cursor.execute('SELECT * FROM students WHERE id=%s',(id,))
        row = cursor.fetchone()
        cursor.close()
        return{
            'id':row[0],
            'name':row[1],
            'course':row[2]
        }
    except:  
        raise HTTPException(status_code=404, detail='Id not found')
    
#Create student record
@app.post('/students')
def create_student_record(student: Student):
    try:
    #print(student.id, student.name, student.course)            
        cursor = connection.cursor()
        cursor.execute('INSERT INTO students VALUES (%s, %s, %s)', (student.id, student.name, student.course))
        connection.commit() 
        cursor.close()
        raise HTTPException(status_code=201, detail= 'Student Record Successfully Created')   
    except psycopg2.IntegrityError:
        connection.rollback()
        raise HTTPException(status_code=400, detail='Id Already Exist')
    
#Replace student record 
@app.put('/students/{id}')
def update_student_record(id: int, student: Student):
    
    try:
        cursor= connection.cursor()
        cursor.execute('Update students SET id=%s, name=%s, course=%s WHERE id=%s', (student.id, student.name, student.course, id))  
        if(cursor.rowcount == 0):
            cursor.close()
            raise HTTPException(status_code=404, detail='Invalid Id')
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200, detail='Record Updated Successfully')  
    except psycopg2.IntegrityError:
        raise HTTPException(status_code=400, detail='New Id already Exist')