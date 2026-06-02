# CompiSMART ⚡

## AI-Powered Social Media Video Comparison Platform

CompiSMART is a production-quality full-stack AI application that compares YouTube videos and Instagram Reels using Retrieval Augmented Generation (RAG), transcript analysis, metadata extraction, vector search, and AI-powered insights.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React + Vite)                   │
│  ┌──────────┐  ┌───────────────┐  ┌───────────────────┐    │
│  │ Video    │  │ Chat          │  │ Transcript        │    │
│  │ Cards    │  │ Interface     │  │ Viewer            │    │
│  └────┬─────┘  └───────┬───────┘  └────────┬──────────┘    │
│       │                │                    │               │
└───────┼────────────────┼────────────────────┼───────────────┘
        │                │                    │
        ▼                ▼                    ▼
┌─────────────────────────────────────────────────────────────┐
│                   Backend (FastAPI)                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌───────────┐  │
│  │ YouTube  │  │Instagram │  │ RAG      │  │ Compare   │  │
│  │ Service  │  │ Service  │  │ Chain    │  │ Engine    │  │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └─────┬─────┘  │
│       │              │             │               │        │
│       ▼              ▼             ▼               ▼        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              AI / ML Layer                           │   │
│  │  ┌────────┐  ┌──────────┐  ┌────────┐  ┌────────┐  │   │
│  │  │ BGE    │  │ ChromaDB │  │ Gemini │  │ Lang-  │  │   │
│  │  │Embeddings│ │VectorDB │  │ 2.5    │  │ Chain  │  │   │
│  │  │        │  │          │  │ Flash  │  │        │  │   │
│  │  └────────┘  └──────────┘  └────────┘  └────────┘  │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Features

- **Video Comparison**: Side-by-side YouTube vs Instagram Reel analysis
- **RAG Chatbot**: ChatGPT-style AI assistant with transcript-backed answers
- **Vector Search**: ChromaDB-powered semantic search across video transcripts
- **Citation System**: Every AI response includes source citations with timestamps
- **Engagement Analytics**: Automated engagement rate calculation and comparison
- **Transcript Processing**: Chunking, embedding, and searchable transcript viewer
- **Conversation Memory**: Multi-turn chat that remembers context
- **Dark/Light Mode**: Premium UI with glassmorphism and smooth animations
- **Export**: Download chat history and analysis reports as markdown
- **Comparative Analysis**: 8 specialized comparison functions

## 🛠️ Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| **Frontend** | React + TypeScript + Vite + Tailwind | Fast dev, type safety, modern tooling |
| **Backend** | Python + FastAPI | Async-native, auto-docs, Pydantic validation |
| **LLM** | Gemini 2.5 Flash | Fast inference, large context, strong reasoning |
| **Embeddings** | BAAI/bge-small-en-v1.5 | Top MTEB ranking, 384-dim, efficient |
| **Vector DB** | ChromaDB | Embeddable, no infra needed, metadata filtering |
| **RAG Framework** | LangChain | Mature abstractions, memory, Gemini integration |
| **YouTube** | youtube-transcript-api + yt-dlp | Reliable transcript + metadata extraction |
| **Instagram** | instaloader / Apify | Multiple extraction strategies |

## 📁 Folder Structure

```
CompiSMART/
├── backend/
│   ├── api/
│   │   └── routes.py           # API endpoints
│   ├── services/
│   │   ├── youtube_service.py  # YouTube data extraction
│   │   ├── instagram_service.py # Instagram data extraction
│   │   └── engagement.py       # Engagement calculations
│   ├── rag/
│   │   ├── chain.py            # LangChain RAG pipeline
│   │   ├── retriever.py        # Vector search retriever
│   │   └── embeddings.py       # BGE embedding model
│   ├── models/
│   │   └── schemas.py          # Pydantic models
│   ├── utils/
│   │   ├── transcript.py       # Transcript processing
│   │   └── helpers.py          # Utilities
│   ├── vector_db/
│   │   └── chroma_store.py     # ChromaDB management
│   ├── prompts/
│   │   ├── system_prompt.py    # System prompt template
│   │   └── comparison.py       # Comparison functions
│   ├── main.py                 # FastAPI entry point
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/         # React components
│   │   ├── hooks/              # Custom React hooks
│   │   ├── services/           # API service layer
│   │   ├── types/              # TypeScript types
│   │   ├── App.tsx             # Main component
│   │   └── index.css           # Design system
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   └── tsconfig.json
└── README.md
```

## ⚡ Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Gemini API Key ([Get one free](https://aistudio.google.com/apikey))

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate    # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env and add your GEMINI_API_KEY

# Start server
python main.py
```

Backend runs at: `http://localhost:8000`
API docs at: `http://localhost:8000/docs`

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Frontend runs at: `http://localhost:5173`

## 📡 API Documentation

### POST /analyze

Submit YouTube and Instagram URLs for comparison analysis.

**Request:**
```json
{
  "youtube_url": "https://www.youtube.com/watch?v=...",
  "instagram_url": "https://www.instagram.com/reel/..."
}
```

**Response:**
```json
{
  "video_a_data": { "video_id": "...", "title": "...", "views": 2450000, ... },
  "video_b_data": { "video_id": "...", "title": "...", "views": 1890000, ... },
  "chunks_stored": 8,
  "status": "success"
}
```

### POST /chat

Send a message to the RAG chatbot.

**Request:**
```json
{
  "message": "Why did Video A perform better?"
}
```

**Response:**
```json
{
  "response": "Based on the transcript analysis...",
  "sources": [
    { "video_source": "Video A", "chunk_number": 5, "timestamp": "00:35–00:48" }
  ]
}
```

### GET /health

```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

## 🧠 How the RAG Pipeline Works

```
User Question
     │
     ▼
┌─────────────┐
│ BGE Embed   │  Generate query embedding
│ Query       │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ ChromaDB    │  Search video_a + video_b collections
│ Retriever   │  Return top-k relevant chunks
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Prompt      │  Inject: system prompt + video metadata
│ Builder     │  + retrieved chunks + conversation history
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Gemini 2.5  │  Generate evidence-based response
│ Flash       │  with citations
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Memory      │  Store Q&A in ConversationBufferMemory
│ Update      │  for multi-turn context
└─────────────┘
```

## 🎨 Screenshots

> Screenshots will be added after deployment

## 🌐 Deployment

### Frontend → Vercel

```bash
cd frontend
npm run build
# Deploy dist/ to Vercel
```

### Backend → Render / Railway

1. Push code to GitHub
2. Connect to Render/Railway
3. Set environment variables:
   - `GEMINI_API_KEY`
   - `APIFY_API_KEY` (optional)
4. Build command: `pip install -r requirements.txt`
5. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

## 🔑 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | ✅ Yes | Google Gemini API key |
| `APIFY_API_KEY` | ❌ Optional | Apify key for Instagram scraping |
| `HOST` | ❌ Optional | Server host (default: 0.0.0.0) |
| `PORT` | ❌ Optional | Server port (default: 8000) |

## 📊 Performance Design

- **Async requests**: All I/O operations are async (FastAPI + asyncio)
- **Caching**: Singleton embedding model, persistent ChromaDB
- **Efficient chunking**: Sentence-aware splitting with overlap
- **Fast retrieval**: 384-dim BGE vectors for quick similarity search
- **Designed for**: 1000+ creators per day

## 🏛️ Architecture Decisions

### Why ChromaDB?
Lightweight, embeddable vector database requiring no infrastructure. Perfect for MVP with persistent storage and metadata filtering support.

### Why BGE-small-en-v1.5?
Top-ranked on MTEB leaderboard for its size. 384-dimensional vectors enable fast similarity computation while maintaining high-quality embeddings.

### Why Gemini 2.5 Flash?
Fastest inference in the Gemini family with a large context window. Excellent instruction following for comparative analysis at a fraction of the cost.

### Why FastAPI?
Async-native Python framework with automatic OpenAPI documentation, Pydantic validation, and excellent performance. Natural fit for AI/ML backends.

## 📜 License

MIT License

---

Built with ❤️ using React, FastAPI, LangChain, ChromaDB, and Gemini 2.5 Flash
