import gradio as gr
import requests
from typing import List, Tuple
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API key from environment
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Backend API URL
API_URL = os.getenv("API_URL", "http://localhost:8000")

def start_debate(topic: str, position1: str, position2: str, rounds: int) -> Tuple[str, str]:
    """
    Start a debate by calling the FastAPI backend
    """
    if not GROQ_API_KEY:
        return "❌ Error: GROQ_API_KEY not found in .env file. Please add it to your .env file.", ""
    
    if not topic or not position1 or not position2:
        return "❌ Please fill in all fields", ""
    
    try:
        # Call backend API
        response = requests.post(
            f"{API_URL}/api/debate/start",
            json={
                "topic": topic,
                "position1": position1,
                "position2": position2,
                "rounds": rounds,
                "api_key": GROQ_API_KEY
            },
            timeout=180  # 3 minutes timeout
        )
        
        if response.status_code != 200:
            return f"❌ Error: {response.json().get('detail', 'Unknown error')}", ""
        
        data = response.json()
        history = data["history"]
        
        # Format the debate transcript
        transcript = f"# 🎭 AI Debate Transcript\n\n"
        transcript += f"**Topic:** {topic}\n\n"
        transcript += f"**Agent 1 ({position1}) vs Agent 2 ({position2})**\n\n"
        transcript += f"**Total Rounds:** {data['total_rounds']}\n\n"
        transcript += "---\n\n"
        
        current_round = 0
        for entry in history:
            if entry["round"] != current_round:
                current_round = entry["round"]
                transcript += f"## Round {current_round}\n\n"
            
            agent_emoji = "🔵" if entry["agent"] == position1 else "🔴"
            transcript += f"{agent_emoji} **{entry['agent']}:**\n\n"
            transcript += f"{entry['text']}\n\n"
        
        # Create plain text version for summary
        plain_transcript = "\n\n".join([f"{h['agent']}: {h['text']}" for h in history])
        
        return transcript, plain_transcript
    
    except requests.exceptions.Timeout:
        return "❌ Request timeout. The debate is taking too long. Try reducing the number of rounds.", ""
    except requests.exceptions.ConnectionError:
        return "❌ Cannot connect to backend. Make sure the FastAPI server is running on http://localhost:8000", ""
    except Exception as e:
        return f"❌ Error: {str(e)}", ""

def generate_summary(topic: str, position1: str, position2: str, plain_transcript: str) -> str:
    """
    Generate a summary of the debate
    """
    if not plain_transcript:
        return "❌ Please start a debate first"
    
    if not GROQ_API_KEY:
        return "❌ Error: GROQ_API_KEY not found in .env file"
    
    try:
        response = requests.post(
            f"{API_URL}/api/debate/summary",
            json={
                "topic": topic,
                "position1": position1,
                "position2": position2,
                "transcript": plain_transcript,
                "api_key": GROQ_API_KEY
            },
            timeout=60
        )
        
        if response.status_code != 200:
            return f"❌ Error: {response.json().get('detail', 'Unknown error')}"
        
        data = response.json()
        return f"## 🏆 Debate Analysis\n\n{data['summary']}"
    
    except requests.exceptions.Timeout:
        return "❌ Request timeout. Try again."
    except requests.exceptions.ConnectionError:
        return "❌ Cannot connect to backend. Make sure the FastAPI server is running."
    except Exception as e:
        return f"❌ Error: {str(e)}"

# Create Gradio Interface
with gr.Blocks(title="AI Debate Platform", theme=gr.themes.Soft()) as demo:
    
    # Header
    gr.Markdown("""
    # 🎭 AI Debate Platform
    ### Multi-Agent Debate System with FastAPI + Gradio
    
    Watch two AI agents debate any topic from different perspectives!
    """)
    
    # State to store transcript
    plain_transcript_state = gr.State("")
    
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("## ⚙️ Configuration")
            
            # Show API key status
            if GROQ_API_KEY:
                gr.Markdown("✅ **API Key:** Loaded from .env file")
            else:
                gr.Markdown("❌ **API Key:** Not found! Add GROQ_API_KEY to your .env file")
            
            topic_input = gr.Textbox(
                label="Debate Topic",
                value="Should artificial intelligence be regulated by governments?",
                lines=3
            )
            
            with gr.Row():
                position1_input = gr.Textbox(
                    label="Agent 1 Position",
                    value="Pro-Regulation"
                )
                position2_input = gr.Textbox(
                    label="Agent 2 Position",
                    value="Anti-Regulation"
                )
            
            rounds_input = gr.Slider(
                minimum=1,
                maximum=5,
                value=3,
                step=1,
                label="Number of Rounds"
            )
            
            start_btn = gr.Button("🚀 Start Debate", variant="primary", size="lg")
            
            gr.Markdown("### 💡 Example Topics")
            
            with gr.Column():
                example_btns = [
                    gr.Button("Remote work vs Office work", size="sm"),
                    gr.Button("Universal Basic Income", size="sm"),
                    gr.Button("Space exploration funding", size="sm"),
                    gr.Button("Social media regulation", size="sm")
                ]
        
        with gr.Column(scale=2):
            gr.Markdown("## 📝 Debate Transcript")
            
            transcript_output = gr.Markdown(
                value="Click 'Start Debate' to begin..."
            )
            
            with gr.Row():
                summary_btn = gr.Button("🏆 Generate Summary", variant="secondary")
            
            summary_output = gr.Markdown(visible=True)
    
    # How to use section
    with gr.Accordion("ℹ️ How to Use", open=False):
        gr.Markdown("""
        ### Quick Start Guide
        
        1. **Setup** (One-time):
           - Add your Groq API key to `.env` file:
```
             GROQ_API_KEY=your_key_here
```
           - Get free key from [console.groq.com](https://console.groq.com)
           - Restart the application
        
        2. **Configure Debate**:
           - Enter a debate topic or click an example
           - Set positions for each agent (e.g., Pro/Con)
           - Choose number of rounds (3 recommended)
        
        3. **Start Debate**:
           - Click "Start Debate" button
           - Wait for agents to argue (1-2 min per round)
           - Watch the debate unfold!
        
        4. **Get Summary**:
           - Click "Generate Summary" after debate
           - AI will analyze and declare a winner
        
        ### Tech Stack
        - **Backend**: FastAPI (Python REST API)
        - **Frontend**: Gradio (Interactive UI)
        - **LLM**: Llama 3.3 70B via Groq
        - **Architecture**: Microservices (Frontend ↔ Backend API)
        """)
    
    # Event handlers
    def update_topic(topic):
        return topic
    
    for btn, topic in zip(example_btns, [
        "Remote work vs Office work",
        "Universal Basic Income",
        "Space exploration funding",
        "Social media regulation"
    ]):
        btn.click(fn=lambda t=topic: t, outputs=topic_input)
    
    start_btn.click(
        fn=start_debate,
        inputs=[topic_input, position1_input, position2_input, rounds_input],
        outputs=[transcript_output, plain_transcript_state]
    )
    
    summary_btn.click(
        fn=generate_summary,
        inputs=[topic_input, position1_input, position2_input, plain_transcript_state],
        outputs=summary_output
    )
    
    # Footer
    gr.Markdown("""
    ---
    **Built with FastAPI + Gradio | Multi-Agent AI Debate System | Free & Fast**
    
    Backend API: `http://localhost:8000` | [API Docs](http://localhost:8000/docs)
    """)

if __name__ == "__main__":
    # Check if API key is loaded
    if not GROQ_API_KEY:
        print("=" * 60)
        print("[WARNING] GROQ_API_KEY not found in .env file!")
        print("=" * 60)
        print("\nPlease add your Groq API key to the .env file:")
        print("  GROQ_API_KEY=your_key_here")
        print("\nGet a free key from: https://console.groq.com")
        print("=" * 60)
        print()
    
    # Check if backend is running
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        if response.status_code == 200:
            print("[OK] Backend is running!")
        else:
            print("[WARN] Backend responded with error")
    except:
        print("[WARNING] Backend is not running!")
        print("Please start the backend first:")
        print("  cd backend && python main.py")
        print()
    
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )