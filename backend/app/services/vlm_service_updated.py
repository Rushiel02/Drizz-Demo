from anthropic import Anthropic
import os
import base64

# CHANGE: Added lightweight function to verify if screen is Instagram post creation
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def is_instagram_post_creation_screen(image_path):
    """
    Uses Claude Vision to check if the screen is Instagram's post creation screen.
    Returns a dict with boolean and reason.
    """
    try:
        with open(image_path, "rb") as img:
            # Fix: Properly encode image data as base64
            image_data = base64.b64encode(img.read()).decode('utf-8')
            prompt = "Question: Is this screenshot showing the Instagram post creation screen where you select photos from the gallery? Answer with yes or no and explain briefly."
            response = client.messages.create(
                model="claude-3-haiku-20240307",  # CHANGE: Using Haiku for speed
                max_tokens=100,
                temperature=0,
                messages=[
                    {"role": "user", "content": [{"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": image_data}}, {"type": "text", "text": prompt}]}
                ]
            )

        text = response.content[0].text.lower()
        return {
            "is_post_creation": text.startswith("yes"),
            "reason": text
        }
    except Exception as e:
        return {"is_post_creation": False, "reason": f"Error during VLM check: {str(e)}"}
