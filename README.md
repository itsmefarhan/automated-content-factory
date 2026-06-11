# 🏭 Automated Newsletter & Social Media Factory
An advanced, multi-agent AI system built using LangGraph, FastAPI, and Next.js. This platform automates the entire content marketing pipeline: tracking trending niche topics from verified sources, synthesizing them into an engaging weekly newsletter, and instantly repurposing that newsletter into platform-optimized social media assets (X Threads, LinkedIn Posts, and TikTok/Reels Video Scripts).

### 🚀 Key Features
**Stateful Multi-Agent Coordination**: Built on LangGraph to allow independent agents to share a unified state, facilitating complex dependencies and structured execution loops.

**Hybrid Trend Hunting**: Implements a fallback data retrieval system. It scans high-quality curated RSS feeds first, seamlessly falling back to the live web via the raw Tavily REST API when data density is low.

**Extreme Performance & Efficiency**: Powered by Groq's hardware acceleration running Llama-3.3-70b-versatile for ultra-low latency inference.

**Deterministic Structured Output**: Social assets are generated using Pydantic schemas enforced directly through the LLM to guarantee perfect backend-to-frontend UI parsing.

**Clean Single-Page Workspace**: A beautiful, responsive Next.js dashboard built with Tailwind CSS featuring async loading tracking and native Markdown rendering.

### Environment variables
Create .env at root of backend dir with the following
- GROQ_API_KEY=api-key-here
- TAVILY_API_KEY=api-key-here
