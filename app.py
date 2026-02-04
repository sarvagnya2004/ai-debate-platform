"""
Hugging Face Spaces entry point - Standalone Gradio app with embedded debate logic.
Uses GROQ_API_KEY from HF Secrets - no separate backend required.
"""
import gradio as gr
import os
from typing import Tuple

# Import LLM service for direct use (no FastAPI backend needed)
from backend.services.llm_service import LLMService

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")


def run_debate(topic: str, position1: str, position2: str, rounds: int) -> Tuple[str, str]:
    """Run debate directly using LLMService (no backend API call)"""
    if not GROQ_API_KEY:
        return "Error: GROQ_API_KEY not configured. Add it in Space Settings > Variables.", ""

    if not topic or not position1 or not position2:
        return "Please fill in all fields", ""

    try:
        llm_service = LLMService(api_key=GROQ_API_KEY)
        history = []
        context = ""

        for round_num in range(1, rounds + 1):
            # Agent 1 argues
            if round_num == 1:
                prompt1 = llm_service.create_debate_prompt(
                    topic=topic, position=position1, round_num=round_num
                )
            else:
                prompt1 = llm_service.create_debate_prompt(
                    topic=topic, position=position1, round_num=round_num, context=context
                )
            arg1 = llm_service.generate_response(prompt1)
            if not arg1:
                return "Failed to generate Agent 1 response", ""
            history.append({"agent": position1, "text": arg1, "round": round_num})

            # Agent 2 responds
            prompt2 = llm_service.create_debate_prompt(
                topic=topic, position=position2, round_num=round_num, opponent_arg=arg1
            )
            arg2 = llm_service.generate_response(prompt2)
            if not arg2:
                return "Failed to generate Agent 2 response", ""
            history.append({"agent": position2, "text": arg2, "round": round_num})
            context = "\n".join([f"{h['agent']}: {h['text']}" for h in history[-4:]])

        # Format transcript
        transcript = "# AI Debate Transcript\n\n"
        transcript += f"**Topic:** {topic}\n\n"
        transcript += f"**Agent 1 ({position1}) vs Agent 2 ({position2})**\n\n"
        transcript += f"**Total Rounds:** {rounds}\n\n---\n\n"
        current_round = 0
        for entry in history:
            if entry["round"] != current_round:
                current_round = entry["round"]
                transcript += f"## Round {current_round}\n\n"
            agent_mark = "🔵" if entry["agent"] == position1 else "🔴"
            transcript += f"{agent_mark} **{entry['agent']}:**\n\n{entry['text']}\n\n"
        plain_transcript = "\n\n".join([f"{h['agent']}: {h['text']}" for h in history])
        return transcript, plain_transcript

    except Exception as e:
        return f"Error: {str(e)}", ""


def run_summary(topic: str, position1: str, position2: str, plain_transcript: str) -> str:
    """Generate summary directly using LLMService"""
    if not plain_transcript:
        return "Please start a debate first"
    if not GROQ_API_KEY:
        return "GROQ_API_KEY not configured in Space Settings"
    try:
        llm_service = LLMService(api_key=GROQ_API_KEY)
        prompt = llm_service.create_summary_prompt(
            topic=topic, position1=position1, position2=position2, transcript=plain_transcript
        )
        summary = llm_service.generate_response(prompt, max_tokens=500)
        return f"## Debate Analysis\n\n{summary}" if summary else "Failed to generate summary"
    except Exception as e:
        return f"Error: {str(e)}"


with gr.Blocks(title="AI Debate Platform", theme=gr.themes.Soft()) as demo:
    gr.Markdown("""
    # AI Debate Platform
    ### Multi-Agent Debate System - Watch two AI agents debate any topic!
    """)
    plain_transcript_state = gr.State("")
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("## Configuration")
            gr.Markdown("Add `GROQ_API_KEY` in Space Settings > Variables for full functionality.")
            topic_input = gr.Textbox(
                label="Debate Topic",
                value="Should artificial intelligence be regulated by governments?",
                lines=3,
            )
            with gr.Row():
                position1_input = gr.Textbox(label="Agent 1 Position", value="Pro-Regulation")
                position2_input = gr.Textbox(label="Agent 2 Position", value="Anti-Regulation")
            rounds_input = gr.Slider(minimum=1, maximum=5, value=3, step=1, label="Number of Rounds")
            start_btn = gr.Button("Start Debate", variant="primary", size="lg")
            gr.Markdown("### Example Topics")
            example_btns = [
                gr.Button("Remote work vs Office work", size="sm"),
                gr.Button("Universal Basic Income", size="sm"),
                gr.Button("Space exploration funding", size="sm"),
                gr.Button("Social media regulation", size="sm"),
            ]
        with gr.Column(scale=2):
            gr.Markdown("## Debate Transcript")
            transcript_output = gr.Markdown(value="Click 'Start Debate' to begin...")
            summary_btn = gr.Button("Generate Summary", variant="secondary")
            summary_output = gr.Markdown(visible=True)

    for btn, topic in zip(
        example_btns,
        ["Remote work vs Office work", "Universal Basic Income", "Space exploration funding", "Social media regulation"],
    ):
        btn.click(fn=lambda t=topic: t, outputs=topic_input)

    start_btn.click(
        fn=run_debate,
        inputs=[topic_input, position1_input, position2_input, rounds_input],
        outputs=[transcript_output, plain_transcript_state],
    )
    summary_btn.click(
        fn=run_summary,
        inputs=[topic_input, position1_input, position2_input, plain_transcript_state],
        outputs=summary_output,
    )


if __name__ == "__main__":
    demo.launch()
