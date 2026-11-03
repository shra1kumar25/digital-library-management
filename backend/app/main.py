from fastapi import FastAPI

app = FastAPI(
    title="Digital Library Management System",
    description="API for managing library books",
    version="1.0.0",
)

# Sample book data
books = [
    {
        "id": 1,
        "title": "Python Programming",
        "author": "John Smith",
        "available": True,
    },
    {
        "id": 2,
        "title": "Clean Code",
        "author": "Robert C. Martin",
        "available": True,
    },
]


@app.get("/")
def home():
    return {
        "message": "Welcome to Digital Library Management System",
        "status": "running",
    }


@app.get("/books")
def get_books():
    return {
        "total_books": len(books),
        "books": books,
    }
