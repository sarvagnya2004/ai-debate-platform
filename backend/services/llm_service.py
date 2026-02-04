from groq import Groq
from typing import Optional

class LLMService:
    def __init__(self, api_key: str, model: str = "llama-3.3-70b-versatile"):
        self.client = Groq(api_key=api_key)
        self.model = model
    
    def generate_response(self, prompt: str, max_tokens: int = 300, temperature: float = 0.8) -> Optional[str]:
        """Generate a response from the LLM"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error generating response: {str(e)}")
            return None
    
    def create_debate_prompt(self, topic: str, position: str, round_num: int, 
                            context: str = "", opponent_arg: str = "") -> str:
        """Create a debate prompt"""
        if round_num == 1 and not opponent_arg:
            return f"""You are participating in a structured debate.

Debate Topic: {topic}
Your Position: {position}
Round: {round_num}

This is the opening round. Make your opening argument.

Provide a strong, logical argument in 2-4 sentences. Be persuasive but respectful."""
        
        elif opponent_arg:
            return f"""You are participating in a structured debate.

Debate Topic: {topic}
Your Position: {position}
Round: {round_num}

Your opponent just argued:
"{opponent_arg}"

Counter their argument effectively and present your position. Provide a strong rebuttal in 2-4 sentences."""
        
        else:
            return f"""You are participating in a structured debate.

Debate Topic: {topic}
Your Position: {position}
Round: {round_num}

Previous arguments:
{context}

Respond to the previous argument and strengthen your position in 2-4 sentences."""
    
    def create_summary_prompt(self, topic: str, position1: str, position2: str, transcript: str) -> str:
        """Create a summary prompt"""
        return f"""Analyze this debate objectively and provide:

1. **Main Arguments Summary** (2-3 sentences total)
2. **Strongest Point from {position1}**
3. **Strongest Point from {position2}**
4. **Winner** (choose one and explain why in 1-2 sentences)

Debate Topic: {topic}

Transcript:
{transcript}

Be decisive and fair in your analysis."""