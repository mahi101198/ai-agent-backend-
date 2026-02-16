# AI-Powered Ecommerce Customer Support Backend

Production-ready FastAPI backend for AI customer support using **Google Gemini**, **Firebase**, and **Pydantic AI**.

## 🏗 Architecture

```
app/
├── main.py                 # FastAPI entry point
├── core/
│   ├── config.py          # Settings & env vars
│   └── firebase.py        # Firebase Admin SDK
├── auth/
│   └── verify_token.py    # Firebase token verification
├── agent/
│   ├── agent.py           # Pydantic AI agent with Gemini
│   ├── models.py          # Agent deps & response models
│   ├── tools.py           # MCP-style tools
│   └── dependencies.py    # Dependency injection
├── services/
│   ├── firestore_service.py   # Firestore abstraction
│   └── product_service.py     # Product search
├── routes/
│   └── chat.py            # POST /chat endpoint
└── schemas/
    ├── request.py         # Request models
    └── response.py        # Response models
```

## 🚀 Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and fill in:

```env
GOOGLE_API_KEY=your_google_api_key_here
FIREBASE_SERVICE_ACCOUNT_PATH=path/to/serviceAccountKey.json
MODEL_NAME=gemini-1.5-pro
```

**Get your Google API Key**: https://aistudio.google.com/app/apikey

**Get Firebase Service Account**:
1. Go to Firebase Console → Project Settings → Service Accounts
2. Click "Generate New Private Key"
3. Save the JSON file and update the path in `.env`

### 3. Run the Server

```bash
uvicorn app.main:app --reload
```

Server will start at `http://localhost:8000`

## 📡 API Usage

### Health Check

```bash
curl http://localhost:8000/
```

### Chat Endpoint

```bash
POST /chat
Authorization: Bearer <Firebase_ID_Token>
Content-Type: application/json

{
  "message": "Where is my order 123?"
}
```

**Response:**

```json
{
  "type": "order_status",
  "message": "Your order has been shipped.",
  "data": {
    "status": "Shipped",
    "eta": "18 Feb"
  }
}
```

## 🔐 Security Features

✅ **User ID Injection**: `user_id` is NEVER accepted as tool input — always injected from authenticated context  
✅ **Ownership Validation**: Order queries validate `order.user_id == authenticated_uid`  
✅ **Service Layer Abstraction**: Tools never access Firestore directly  
✅ **Safe Data Exposure**: Only whitelisted fields returned in responses  

## 🛠 Available Tools

The agent has access to four MCP-style tools:

1. **`get_order_status`** — Fetch order status with ownership validation
2. **`get_wallet_balance`** — Get user wallet balance
3. **`get_user_profile`** — Retrieve safe profile fields
4. **`search_products`** — Keyword search (max 5 results)

## 💾 Firestore Schema

### Collections

**`orders/{order_id}`**
```json
{
  "user_id": "string",
  "status": "string",
  "eta": "string",
  "items": []
}
```

**`wallets/{uid}`**
```json
{
  "balance": 0,
  "currency": "USD"
}
```

**`users/{uid}`**
```json
{
  "name": "string",
  "email": "string",
  "phone": "string"
}
```

**`products/{product_id}`**
```json
{
  "name": "string",
  "description": "string",
  "category": "string",
  "price": 0,
  "stock": 0
}
```

**`conversations/{uid}/messages/{message_id}`**
```json
{
  "role": "user|assistant",
  "content": "string",
  "timestamp": "datetime"
}
```

## 🧠 Conversation Memory

The agent maintains conversation history in Firestore:
- Last 10 messages per user stored in `conversations/{uid}/messages`
- Last 6 messages (3 exchanges) included in agent context
- Automatic message persistence on every interaction

## 🔄 Future Extensions

The architecture is designed to support:
- Multi-tenant deployments
- External MCP server registration
- Vector search for products
- Human escalation workflows
- Analytics and monitoring

## 📝 Development

**Run syntax checks:**
```bash
python -m py_compile app/main.py
```

**Format code:**
```bash
black app/
```

**Type checking:**
```bash
mypy app/
```

## 📄 License

MIT
