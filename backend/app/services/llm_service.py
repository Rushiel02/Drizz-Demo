import requests
import json
import time
from typing import Dict, Any, Optional
from app.config import (
    ANTHROPIC_API_KEY, API_TIMEOUT, MAX_TOKENS
)

class LLMService:
    """LLM service using Anthropic API directly"""
    
    def __init__(self):
        self.api_key = ANTHROPIC_API_KEY
        self.api_url = "https://api.anthropic.com/v1/messages"
        status = "Available" if self.api_key else "Missing API Key"
        print(f"LLM Service initialized with Anthropic API: {status}")

# Global service instance
llm_service = LLMService()

def get_llm_response(question: str, platform: str = "instagram") -> str:
    """
    Generate research content using Anthropic API directly
    """
    if not llm_service.api_key or llm_service.api_key == "your_anthropic_key_here":
        return _create_sample_content(question)
    
    try:
        # Create research prompt
        research_prompt = f"""You are a research analyst. Provide a comprehensive research analysis for: {question}

Format your response as a social media ready research summary with:

🔍 RESEARCH FINDINGS (3-4 specific, current findings)
📊 KEY DATA POINTS (actual numbers, statistics, or metrics if available) 
🚀 FUTURE IMPLICATIONS (2-3 forward-looking insights)
💡 ACTIONABLE INSIGHTS (practical takeaways)

Make it engaging and informative. Use emojis and bullet points. Keep it concise but detailed.
Do NOT use generic placeholder text - provide actual research insights about the topic."""

        headers = {
            "x-api-key": llm_service.api_key,
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }
        
        payload = {
            "model": "claude-3-haiku-20240307",
            "max_tokens": MAX_TOKENS,
            "messages": [
                {
                    "role": "user", 
                    "content": research_prompt
                }
            ]
        }
        
        print(f"🔄 Calling Anthropic API for: {question[:50]}...")
        
        response = requests.post(
            llm_service.api_url,
            headers=headers,
            json=payload,
            timeout=API_TIMEOUT
        )
        
        print(f"📊 Anthropic API Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            content = result['content'][0]['text']
            
            # Format the response properly and clean Unicode
            formatted_response = f"Research Analysis: {question}\n\n{content}\n\n#Research #Analysis #Insights #Innovation"
            
            # Clean any problematic Unicode characters
            try:
                cleaned_response = formatted_response.encode('ascii', 'ignore').decode('ascii')
                if not cleaned_response.strip():
                    cleaned_response = _create_sample_content(question)
                print(f"✅ Generated {len(cleaned_response)} characters of research content")
                return cleaned_response
            except Exception as e:
                print(f"⚠️ Unicode cleaning error: {e}")
                return _create_sample_content(question)
            
        else:
            error_detail = response.text[:200] if response.text else "Unknown error"
            print(f"❌ Anthropic API Error {response.status_code}: {error_detail}")
            return _create_sample_content(question)
            
    except requests.exceptions.Timeout:
        print("⏰ Anthropic API request timed out")
        return _create_sample_content(question)
    except Exception as e:
        print(f"💥 Anthropic API call failed: {str(e)}")
        return _create_sample_content(question)


def _create_sample_content(question: str) -> str:
    """Create structured sample content for research queries"""
    content = f"""Research Analysis: {question}

Key Findings:
- Emerging trends in the field
- Significant market developments
- Expert consensus and insights

Important Data Points:
- Growth metrics and statistics
- Performance indicators
- Market size and projections

Future Outlook:
- Predicted developments
- Strategic opportunities
- Potential challenges

Actionable Insights:
- Recommended approaches
- Best practices
- Implementation strategies

#Research #Analysis #Insights #Innovation"""
    
    # Clean Unicode characters
    try:
        return content.encode('ascii', 'ignore').decode('ascii')
    except:
        return f"Research content generated for: {question}"

def format_research_content(content: str, original_query: str) -> str:
    """Enhanced content formatting with DSPy-like structure"""
    lines = content.split('\n')
    formatted_lines = []
    
    # Add title
    formatted_lines.append(f"🔍 Research: {original_query}")
    formatted_lines.append("")
    
    for line in lines:
        line = line.strip()
        if line:
            # Add structured formatting
            if line.startswith('1.') or line.startswith('2.') or line.startswith('3.'):
                line = f"🔹 {line[2:].strip()}"
            elif line.startswith('-') or line.startswith('•'):
                line = f"💡 {line[1:].strip()}"
            elif line.lower().startswith('key') or line.lower().startswith('important'):
                line = f"📊 {line}"
            elif line.lower().startswith('future') or line.lower().startswith('trend'):
                line = f"🚀 {line}"
            
            formatted_lines.append(line)
    
    # Add social media elements
    formatted_lines.extend([
        "",
        "#Research #Innovation #Trends #Analysis #TechInsights #DataDriven"
    ])
    
    return '\n'.join(formatted_lines)

def format_for_instagram(content: str) -> str:
    """
    Enhanced Instagram formatting with DSPy optimization
    """
    if llm_service.dspy_system:
        try:
            optimized = llm_service.dspy_system.optimize_for_platform(content, "instagram")
            return optimized
        except Exception as e:
            print(f"DSPy Instagram optimization failed: {e}")
    
    # Fallback Instagram formatting
    lines = content.split('\n')
    instagram_lines = []
    
    for line in lines:
        line = line.strip()
        if line:
            # Instagram-specific formatting
            if line.startswith('🔹'):
                line = line.replace('🔹', '💎')
            elif line.startswith('📊'):
                line = line.replace('📊', '📈')
            elif line.startswith('🚀'):
                line = line.replace('🚀', '✨')
            elif line.startswith('💡'):
                line = line.replace('💡', '🎯')
            
            instagram_lines.append(line)
    
    # Add Instagram-specific hashtags
    instagram_content = '\n'.join(instagram_lines)
    
    if not any(tag in instagram_content for tag in ['#Research', '#Innovation']):
        instagram_content += "\n\n#Research #Innovation #AI #Tech #Insights #TrendAlert #Knowledge #Future"
    
    return instagram_content

def get_instagram_caption(question: str) -> str:
    """
    Generate a SHORT Instagram-optimized caption (max 500 chars)
    Maintains the same style as UI content but much more concise
    """
    if not llm_service.api_key or llm_service.api_key == "your_anthropic_key_here":
        return _create_short_instagram_content(question)
    
    try:
        # Create Instagram-specific prompt for short content
        instagram_prompt = f"""Create a SHORT Instagram caption for: {question}

Requirements:
- Maximum 500 characters total
- Use the same emoji style as research posts (🔍📊🚀💡)
- Include 2-3 key insights only
- End with 3-5 relevant hashtags
- Keep the same professional tone but much more concise
- Format like this example:

🔍 {question}

📊 Key insight 1
🚀 Key insight 2  
💡 Key insight 3

#Research #Innovation #Tech

Keep it engaging but SHORT - this goes directly into Instagram caption field."""

        headers = {
            "x-api-key": llm_service.api_key,
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }
        
        payload = {
            "model": "claude-3-haiku-20240307",
            "max_tokens": 200,  # Much smaller for short captions
            "messages": [
                {
                    "role": "user", 
                    "content": instagram_prompt
                }
            ]
        }
        
        print(f"🔄 Generating SHORT Instagram caption for: {question[:50]}...")
        
        response = requests.post(
            llm_service.api_url,
            headers=headers,
            json=payload,
            timeout=API_TIMEOUT
        )
        
        if response.status_code == 200:
            result = response.json()
            content = result['content'][0]['text'].strip()
            
            # Ensure it's not too long
            if len(content) > 500:
                content = content[:497] + "..."
            
            # Clean Unicode characters for ADB compatibility
            try:
                cleaned_content = content.encode('ascii', 'ignore').decode('ascii')
                if not cleaned_content.strip():
                    cleaned_content = _create_short_instagram_content(question)
                print(f"✅ Generated SHORT Instagram caption: {len(cleaned_content)} characters")
                return cleaned_content
            except Exception as e:
                print(f"⚠️ Unicode cleaning error: {e}")
                return _create_short_instagram_content(question)
            
        else:
            print(f"❌ Anthropic API Error {response.status_code}")
            return _create_short_instagram_content(question)
            
    except Exception as e:
        print(f"💥 Short caption generation failed: {str(e)}")
        return _create_short_instagram_content(question)

def _create_short_instagram_content(question: str) -> str:
    """Create a short Instagram caption as fallback"""
    content = f"""🔍 {question}

📊 Key findings from latest research
🚀 Emerging trends and insights  
💡 Actionable takeaways for growth

#Research #Innovation #Tech #AI #Insights"""
    
    # Ensure under 500 chars and clean Unicode
    if len(content) > 500:
        content = content[:497] + "..."
    
    try:
        return content.encode('ascii', 'ignore').decode('ascii')
    except:
        return f"Research insights: {question} #Research #Innovation #Tech"

def get_service_status() -> Dict[str, Any]:
    """Get comprehensive service status"""
    return {
        "anthropic_configured": bool(llm_service.api_key and llm_service.api_key != "your_anthropic_key_here"),
        "service_type": "Anthropic Claude API",
        "model": "claude-3-sonnet-20240229",
        "preferred_service": "Anthropic",
        "api_available": bool(llm_service.api_key)
    }
