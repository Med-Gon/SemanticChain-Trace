from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import trace, admin, auth, sparql, iot, graphql
from strawberry.fastapi import GraphQLRouter

app = FastAPI(
    title="SemanticChain-Trace Middleware",
    description="Middleware for Semantic-Enriched Supply Chain Traceability",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(trace.router, prefix="/api/v1/trace", tags=["traceability"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["admin"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(sparql.router, prefix="/api/v1/sparql", tags=["sparql"])
app.include_router(iot.router, prefix="/api/v1/iot", tags=["iot"])
app.include_router(GraphQLRouter(graphql.schema), prefix="/graphql", tags=["graphql"])

@app.get("/")
async def root():
    return {"message": "Welcome to SemanticChain-Trace API (Moroccan Strawberry Edition)"}
