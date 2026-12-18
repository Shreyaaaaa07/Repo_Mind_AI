# 🚀 RepoMind AI

> **AI-Powered Enterprise Code Intelligence Platform**

RepoMind AI is an AI-powered code intelligence platform that allows developers to interact with an entire GitHub repository using natural language.

Instead of manually navigating through hundreds or thousands of files, developers can ask questions such as:

- "What does this project do?"
- "Where is authentication implemented?"
- "Explain how the API request flows through the project."
- "Which file contains the database connection?"
- "Find the function responsible for user registration."
- "Explain this class in simple terms."
- "How are the different modules connected?"

RepoMind AI analyzes the actual source code of a repository, understands its structure, creates semantic embeddings, stores them in a vector database, and retrieves the most relevant code when answering user questions.

---

# 📌 Table of Contents

- [Problem Statement](#-problem-statement)
- [Proposed Solution](#-proposed-solution)
- [Key Features](#-key-features)
- [How RepoMind AI Works](#-how-repomind-ai-works)
- [System Architecture](#-system-architecture)
- [Architecture Flow](#-architecture-flow)
- [Project Structure](#-project-structure)
- [Frontend](#-frontend)
- [Backend](#-backend)
- [Repository Processing Pipeline](#-repository-processing-pipeline)
- [AST-Based Code Understanding](#-ast-based-code-understanding)
- [Embedding Generation](#-embedding-generation)
- [Vector Database](#-vector-database)
- [Semantic Search](#-semantic-search)
- [AI / LLM Layer](#-ai--llm-layer)
- [End-to-End Workflow](#-end-to-end-workflow)
- [API Endpoints](#-api-endpoints)
- [Technology Stack](#-technology-stack)
- [Installation](#-installation)
- [Running the Project](#-running-the-project)
- [Example Workflow](#-example-workflow)
- [Advantages](#-advantages)
- [Future Improvements](#-future-improvements)
- [Project Use Cases](#-project-use-cases)
- [Conclusion](#-conclusion)

---

# 🎯 Problem Statement

Modern software projects can contain hundreds or even thousands of files.

Understanding an unfamiliar codebase manually requires developers to:

1. Search through multiple files.
2. Understand classes and functions.
3. Trace dependencies.
4. Understand how different modules interact.
5. Identify APIs and important components.
6. Read documentation.
7. Understand the overall architecture.

Traditional keyword-based search is useful for finding exact names, but it cannot understand the **semantic meaning of code**.

For example, searching:

```text
Where is user authentication handled?

# System Architecture 

┌───────────────────────────────────────────────┐
│                  FRONTEND                     │
│                                               │
│  Repository URL + Natural Language Query      │
│                                               │
│              React Application                │
└───────────────────────┬───────────────────────┘
                        │
                        │ HTTP / REST API
                        ▼
┌───────────────────────────────────────────────┐
│                   BACKEND                     │
│                                               │
│                 FastAPI                       │
│                                               │
│  Repository Router                            │
│  Search Router                                │
│  Repository Services                          │
└───────────────────────┬───────────────────────┘
                        │
                        ▼
┌───────────────────────────────────────────────┐
│            REPOSITORY PROCESSING              │
│                                               │
│  GitHub Clone                                 │
│  File Scanner                                 │
│  Tree-sitter Parser                           │
│  AST Extractor                                │
└───────────────────────┬───────────────────────┘
                        │
                        ▼
┌───────────────────────────────────────────────┐
│              EMBEDDING LAYER                  │
│                                               │
│          Sentence Transformers                │
│                                               │
│          all-MiniLM-L6-v2                     │
│                                               │
│          384-Dimensional Vectors              │
└───────────────────────┬───────────────────────┘
                        │
                        ▼
┌───────────────────────────────────────────────┐
│              VECTOR DATABASE                  │
│                                               │
│                   Qdrant                      │
│                                               │
│          Semantic Similarity Search           │
└───────────────────────┬───────────────────────┘
                        │
                        ▼
┌───────────────────────────────────────────────┐
│                  AI LAYER                     │
│                                               │
│              LLM / RAG Pipeline               │
│                                               │
│    Retrieved Code + User Question             │
│                    ↓                          │
│            Contextual Answer                  │
└───────────────────────────────────────────────┘

# 🔄 Architecture Flow

                  USER
                    │
                    ▼
          ┌──────────────────┐
          │    FRONTEND      │
          │     React        │
          └────────┬─────────┘
                   │
                   │ Repository URL
                   │ / User Query
                   ▼
          ┌──────────────────┐
          │     FASTAPI      │
          │     BACKEND      │
          └────────┬─────────┘
                   │
          ┌────────┴─────────┐
          │                  │
          ▼                  ▼
   Repository Flow      Search Flow
          │                  │
          ▼                  ▼
    GitHub Clone       Query Embedding
          │                  │
          ▼                  ▼
    File Scanning       Qdrant Search
          │                  │
          ▼                  ▼
   Tree-sitter Parser   Relevant Chunks
          │                  │
          ▼                  │
     AST Extraction          │
          │                  │
          ▼                  │
    Code Chunking            │
          │                  │
          ▼                  │
  Embedding Generation       │
          │                  │
          ▼                  │
        Qdrant ◄─────────────┘
          │
          ▼
   Relevant Code Context
          │
          ▼
        LLM
          │
          ▼
  Natural Language Answer
          │
          ▼
       FRONTEND
          │
          ▼
         USER

