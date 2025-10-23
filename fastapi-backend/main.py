from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
from agentapp.customerService import build_graph

from agentapp.toolExecutionService import process_query, get_pending_executions, approve_execution, pending_executions, agent_sessions

graph = build_graph()
app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Issue(BaseModel):
    userID: str
    userName: str
    issueDescription: str
    issueTitle: str

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    success: bool
    message: str
    token: str = None

class StartExecutionRequest(BaseModel):
    issueDescription: str

class AgentQuery(BaseModel):
    query: str

payment_status_data = [
    {"userID": "U001", "paymentStatus": "Pending", "policyNumber": "12345", "amount": 1500.00},
    {"userID": "U002", "paymentStatus": "Completed", "policyNumber": "12346", "amount": 2200.50},
    {"userID": "U003", "paymentStatus": "Failed", "policyNumber": "12347", "amount": 800.75},
    {"userID": "U004", "paymentStatus": "Processing", "policyNumber": "12348", "amount": 3100.25},
    {"userID": "U005", "paymentStatus": "Completed", "policyNumber": "12349", "amount": 950.00},
    {"userID": "U006", "paymentStatus": "Pending", "policyNumber": "12350", "amount": 1750.80}
]

transaction_documents = [
    {"userID": "U001", "transactionID": "TXN001", "transactionStatus": "Pending", "documentType": "Payment Receipt", "documentID": "DOC12345", "createdDate": "2024-01-15", "lastUpdated": "2024-01-16"},
    {"userID": "U002", "transactionID": "TXN002", "transactionStatus": "Completed", "documentType": "Payment Confirmation", "documentID": "DOC12346", "createdDate": "2024-01-14", "lastUpdated": "2024-01-15"},
    {"userID": "U003", "transactionID": "TXN003", "transactionStatus": "Failed", "documentType": "Payment Failure Notice", "documentID": "DOC12347", "createdDate": "2024-01-13", "lastUpdated": "2024-01-14"},
    {"userID": "U004", "transactionID": "TXN004", "transactionStatus": "Processing", "documentType": "Payment Processing", "documentID": "DOC12348", "createdDate": "2024-01-16", "lastUpdated": "2024-01-16"},
    {"userID": "U005", "transactionID": "TXN005", "transactionStatus": "Completed", "documentType": "Payment Receipt", "documentID": "DOC12349", "createdDate": "2024-01-12", "lastUpdated": "2024-01-13"},
    {"userID": "U006", "transactionID": "TXN006", "transactionStatus": "Pending", "documentType": "Payment Authorization", "documentID": "DOC12350", "createdDate": "2024-01-17", "lastUpdated": "2024-01-17"}
]

issues_data = [
    {"userID": "U001", "userName": "John Doe", "issueDescription": "Payment status not reflected for policy 12345", "issueTitle": "Payment Issue"},
    {"userID": "U002", "userName": "Jane Smith", "issueDescription": "Need to update second name from policy 12324", "issueTitle": "Update Second Name"},
    {"userID": "U003", "userName": "Mike Johnson", "issueDescription": "Data export functionality broken", "issueTitle": "Export Bug"},
    {"userID": "U004", "userName": "Sarah Wilson", "issueDescription": "Email notifications not working", "issueTitle": "Email Bug"},
    {"userID": "U005", "userName": "David Brown", "issueDescription": "Page loading very slowly", "issueTitle": "Performance Issue"},
    {"userID": "U006", "userName": "Lisa Garcia", "issueDescription": "Cannot upload files", "issueTitle": "Upload Error"},
    {"userID": "U007", "userName": "Robert Taylor", "issueDescription": "Search function returns no results", "issueTitle": "Search Bug"},
    {"userID": "U008", "userName": "Emily Davis", "issueDescription": "Profile picture not displaying", "issueTitle": "Display Issue"},
    {"userID": "U009", "userName": "James Miller", "issueDescription": "Password reset not working", "issueTitle": "Reset Error"},
    {"userID": "U010", "userName": "Maria Rodriguez", "issueDescription": "Mobile app crashes on startup", "issueTitle": "Crash Bug"},
    {"userID": "U011", "userName": "Kevin Lee", "issueDescription": "Data synchronization failed", "issueTitle": "Sync Error"},
    {"userID": "U012", "userName": "Amanda White", "issueDescription": "Report generation timeout", "issueTitle": "Timeout Issue"},
    {"userID": "U013", "userName": "Christopher Hall", "issueDescription": "API response returning 500 error", "issueTitle": "API Error"},
    {"userID": "U014", "userName": "Jessica Young", "issueDescription": "Calendar events not saving", "issueTitle": "Save Bug"},
    {"userID": "U015", "userName": "Daniel King", "issueDescription": "Notification settings reset automatically", "issueTitle": "Settings Issue"},
    {"userID": "U016", "userName": "Ashley Wright", "issueDescription": "Chart data not updating", "issueTitle": "Chart Bug"},
    {"userID": "U017", "userName": "Matthew Lopez", "issueDescription": "User permissions not applied correctly", "issueTitle": "Permission Error"},
    {"userID": "U018", "userName": "Stephanie Hill", "issueDescription": "Form validation errors", "issueTitle": "Validation Bug"},
    {"userID": "U019", "userName": "Andrew Scott", "issueDescription": "Database connection timeout", "issueTitle": "DB Error"},
    {"userID": "U020", "userName": "Rachel Green", "issueDescription": "Print functionality not working", "issueTitle": "Print Issue"},
    {"userID": "U021", "userName": "Joshua Adams", "issueDescription": "Theme settings not persisting", "issueTitle": "Theme Bug"},
    {"userID": "U022", "userName": "Nicole Baker", "issueDescription": "Backup process failing", "issueTitle": "Backup Error"},
    {"userID": "U023", "userName": "Ryan Gonzalez", "issueDescription": "Language translation missing", "issueTitle": "Translation Issue"},
    {"userID": "U024", "userName": "Megan Nelson", "issueDescription": "Video playback stuttering", "issueTitle": "Video Bug"},
    {"userID": "U025", "userName": "Brandon Carter", "issueDescription": "Shopping cart items disappearing", "issueTitle": "Cart Error"},
    {"userID": "U026", "userName": "Samantha Mitchell", "issueDescription": "Two-factor authentication failing", "issueTitle": "2FA Issue"},
    {"userID": "U027", "userName": "Justin Perez", "issueDescription": "Image compression quality poor", "issueTitle": "Image Bug"},
    {"userID": "U028", "userName": "Brittany Roberts", "issueDescription": "Keyboard shortcuts not responding", "issueTitle": "Shortcut Error"},
    {"userID": "U029", "userName": "Tyler Turner", "issueDescription": "Auto-save feature not working", "issueTitle": "Save Issue"},
    {"userID": "U030", "userName": "Kayla Phillips", "issueDescription": "Social media integration broken", "issueTitle": "Social Bug"},
    {"userID": "U031", "userName": "Nathan Campbell", "issueDescription": "Memory usage extremely high", "issueTitle": "Memory Issue"},
    {"userID": "U032", "userName": "Alexis Parker", "issueDescription": "Drag and drop not functioning", "issueTitle": "DnD Error"},
    {"userID": "U033", "userName": "Jordan Evans", "issueDescription": "Timezone conversion incorrect", "issueTitle": "Timezone Bug"},
    {"userID": "U034", "userName": "Taylor Edwards", "issueDescription": "Batch processing stuck", "issueTitle": "Batch Issue"},
    {"userID": "U035", "userName": "Morgan Collins", "issueDescription": "SSL certificate expired", "issueTitle": "SSL Error"},
    {"userID": "U036", "userName": "Casey Stewart", "issueDescription": "Pagination not working correctly", "issueTitle": "Pagination Bug"},
    {"userID": "U037", "userName": "Alex Sanchez", "issueDescription": "Webhook delivery failing", "issueTitle": "Webhook Issue"},
    {"userID": "U038", "userName": "Jamie Morris", "issueDescription": "Cache invalidation problems", "issueTitle": "Cache Error"},
    {"userID": "U039", "userName": "Riley Rogers", "issueDescription": "File permissions too restrictive", "issueTitle": "Permission Bug"},
    {"userID": "U040", "userName": "Avery Reed", "issueDescription": "Scheduled tasks not running", "issueTitle": "Scheduler Issue"},
    {"userID": "U041", "userName": "Quinn Cook", "issueDescription": "Load balancer health check failing", "issueTitle": "LB Error"},
    {"userID": "U042", "userName": "Sage Bailey", "issueDescription": "Session timeout too aggressive", "issueTitle": "Session Bug"},
    {"userID": "U043", "userName": "River Rivera", "issueDescription": "Audit log entries missing", "issueTitle": "Audit Issue"},
    {"userID": "U044", "userName": "Phoenix Cooper", "issueDescription": "Rate limiting too strict", "issueTitle": "Rate Error"},
    {"userID": "U045", "userName": "Skylar Richardson", "issueDescription": "Geolocation services unavailable", "issueTitle": "Location Bug"},
    {"userID": "U046", "userName": "Dakota Cox", "issueDescription": "Encryption key rotation failed", "issueTitle": "Crypto Issue"},
    {"userID": "U047", "userName": "Rowan Ward", "issueDescription": "Microservice communication timeout", "issueTitle": "Service Error"},
    {"userID": "U048", "userName": "Sage Torres", "issueDescription": "Container orchestration failing", "issueTitle": "Container Bug"},
    {"userID": "U049", "userName": "Finley Peterson", "issueDescription": "Message queue overflow", "issueTitle": "Queue Issue"},
    {"userID": "U050", "userName": "Emery Gray", "issueDescription": "CDN cache not updating", "issueTitle": "CDN Error"}
]


class ApprovalRequest(BaseModel):
    execution_id: str
    approved: bool
    feedback: Optional[str] = None

@app.options("/issues")
async def options_issues():
    return Response(status_code=200)

@app.options("/login")
async def options_login():
    return Response(status_code=200)

@app.options("/start-execution")
async def options_start_execution():
    return Response(status_code=200)

@app.options("/process-query")
async def options_process_sopquery():
    return Response(status_code=200)

@app.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    # Debug logging
    print(f"Received username: '{request.username}', password: '{request.password}'")
    
    # Hardcoded credentials
    if request.username == "admin" and request.password == "password":
        return LoginResponse(
            success=True,
            message="Login successful",
            token="dummy-jwt-token-123"
        )
    else:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

@app.get("/")
async def root():
    return {"message": "FastAPI server is running"}

@app.get("/issues", response_model=List[Issue])
async def get_issues():
    return issues_data


@app.post("/process-sopquery")
async def process_sopquery(request: AgentQuery):
    print(f"SOP Execution started for issue: {request.query}")
    response = process_query(request)
    print(f"SOP sopquery invocation response: {response}")
    return {"status": "success", "message": "SOP execution started", "response": response}

@app.post("/start-execution")
async def start_execution(request: StartExecutionRequest):
    print(f"SOP Execution started for issue: {request.issueDescription}")
    response = graph.invoke({"question": request.issueDescription})
    print(f"SOP graph invocation response: {response}")
    return {"status": "success", "message": "SOP execution started", "response": response}

@app.get("/getPaymentStatus/{userID}")
async def get_payment_status(userID: str):
    payment_info = next((item for item in payment_status_data if item["userID"] == userID), None)
    if payment_info:
        return payment_info
    else:
        raise HTTPException(status_code=404, detail="User not found")

@app.get("/getTransactionDoc/{userID}")
async def get_transaction_doc(userID: str):
    transaction_doc = next((item for item in transaction_documents if item["userID"] == userID), None)
    if transaction_doc:
        return transaction_doc
    else:
        raise HTTPException(status_code=404, detail="Transaction document not found for user")

@app.get("/executions/pending")
async def get_pending_execution_endpoint():
    """Get all pending tool executions"""
    all_executions = get_pending_executions()
    print(f"agent_sessions: >>>>>>>>>> {agent_sessions}")
    return all_executions

@app.post("/executions/approve")
async def approve_execution_endpoint(request: ApprovalRequest):
    """Approve or reject tool execution"""
    print(f"Received approval request: {request}")
    if request.execution_id not in pending_executions:
        raise HTTPException(status_code=404, detail="Execution not found")

    res = approve_execution(request)
    print(f"agent_sessions: >>>>>>>>>> {agent_sessions}")
    return res

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)