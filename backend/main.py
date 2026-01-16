from fastapi import FastAPI, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import os

from backend.database import get_db, engine
import backend.models as models
from backend.auth import get_current_user, create_access_token, authenticate_user
from backend.routes import document_routes, users, shifts, clients
from backend.websockets.notifications import websocket_endpoint

# Create database tables
models.Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(title="Security Management System API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(document_routes.router)
app.include_router(users.router)
app.include_router(shifts.router)
app.include_router(clients.router)


# WebSocket endpoint for real-time notifications
app.websocket("/ws/notifications")(websocket_endpoint)

# Run the application
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
