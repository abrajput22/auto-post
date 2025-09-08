import os
import sys
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
import requests
from dotenv import load_dotenv

# Fix encoding for Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

load_dotenv()

# Instagram Graph API credentials
PAGE_ACCESS_TOKEN = "EAALFJWccgHYBPasiq58SYSBfZAO2YQrz2yxOVuXCeS19KU4ZBSdEZC0O8XSw2OZCRukTv4XzIwOVaqOSMdctOrwbnZBKd1NOK4pXMwr7CrWBZCfLnIT2ZCx1okJpedAFOMcx1MlZAlMiY23bil7iYQs7MtPAkGA3MYLz72aYDfMUsvgyZAgpdk4RH6VikzqT9HeHSNgMDRdb5"
IG_USER_ID = "17841472634175163"
GEMINI_API_KEY = "AIzaSyD9f8y0U7XTrfNKy6ql64jDOR7AsXWysgo"

from typing import TypedDict

class InstagramState(TypedDict):
    image_url: str
    image_prompt: str
    user_topic: str
    caption: str
    post_result: str

def get_next_topic():
    """Get next pending topic from CSV"""
    import csv
    with open('topics.csv', 'r') as file:
        reader = csv.DictReader(file)
        topics = list(reader)
    
    for topic in topics:
        if topic['status'] == 'pending':
            return topic['topic']
    
    return "random beautiful scene"  # fallback

def update_topic_status(topic_name, status):
    """Update topic status in CSV"""
    import csv
    with open('topics.csv', 'r') as file:
        reader = csv.DictReader(file)
        topics = list(reader)
    
    for i, topic in enumerate(topics):
        if topic['topic'] == topic_name:
            topics[i]['status'] = status
            break
    
    with open('topics.csv', 'w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=['topic', 'status'])
        writer.writeheader()
        writer.writerows(topics)

def generate_image_url(state: InstagramState):
    """Generate AI image using Pollinations"""
    user_topic = get_next_topic()
    
    llm = ChatOpenAI(
        model="gemini-2.0-flash",
        api_key=GEMINI_API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )
    
    prompt = f"""Create a stunning visual prompt for: {user_topic}
    
    Requirements:
    - Professional cinematic photography style
    - Vibrant colors and perfect lighting (golden hour, soft natural light)
    - High-end quality (4K, ultra-detailed, sharp focus)
    - Engaging composition with depth of field
    - Family-friendly and Instagram-worthy
    - No special characters or line breaks
    
    Example: "Cinematic 4K photograph golden hour lighting vibrant colors professional composition ultra detailed sharp focus beautiful {user_topic} scene Instagram worthy family friendly content"
    
    Generate enhanced visual prompt:"""
    
    response = llm.invoke([HumanMessage(content=prompt)])
    image_prompt = response.content.strip()
    
    import urllib.parse
    # Add quotes around prompt like the working example
    quoted_prompt = f'"{image_prompt}"'
    encoded_prompt = urllib.parse.quote(quoted_prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1080&height=1080"
    
    return {"image_url": image_url, "image_prompt": image_prompt, "user_topic": user_topic}

def generate_caption(state: InstagramState):
    """Generate engaging Instagram caption using Gemini"""
    llm = ChatOpenAI(
        model="gemini-2.0-flash",
        api_key=GEMINI_API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )
    
    image_description = state.get("image_prompt", "beautiful image")
    
    prompt = f"""Create a viral Instagram caption for: {image_description}
    
    Style requirements:
    - Hook: Start with engaging question or statement
    - Emotion: Add relevant emoji (2-3 max)
    - Call-to-action: Encourage engagement
    - Hashtags: 5-7 trending, relevant hashtags
    - Length: Under 150 characters total
    - Tone: Inspirational, relatable, or motivational
    
    Example: "Golden hour magic ✨ What's your favorite time to capture memories? Drop a 📸 below! #GoldenHour #Photography #Memories #Sunset #Inspiration"
    
    Generate viral caption:"""
    
    response = llm.invoke([HumanMessage(content=prompt)])
    return {"caption": response.content.strip()}

def post_to_instagram(state: InstagramState):
    """Post to Instagram using Graph API"""
    try:
        # Step 1: Create media object
        media_url = f"https://graph.facebook.com/v22.0/{IG_USER_ID}/media"
        media_data = {
            "image_url": state["image_url"],
            "caption": state["caption"],
            "access_token": PAGE_ACCESS_TOKEN
        }
        
        media_response = requests.post(media_url, data=media_data)
        media_result = media_response.json()
        
        if "id" not in media_result:
            update_topic_status(state["user_topic"], "failed")
            return {"post_result": f"❌ Media creation failed: {media_result}"}
            
        # Step 2: Publish media
        publish_url = f"https://graph.facebook.com/v22.0/{IG_USER_ID}/media_publish"
        publish_data = {
            "creation_id": media_result["id"],
            "access_token": PAGE_ACCESS_TOKEN
        }
        
        publish_response = requests.post(publish_url, data=publish_data)
        publish_result = publish_response.json()
        
        if "id" in publish_result:
            update_topic_status(state["user_topic"], "completed")
            result = f"✅ Posted successfully! ID: {publish_result['id']}"
        else:
            update_topic_status(state["user_topic"], "failed")
            result = f"❌ Publish failed: {publish_result}"
            
    except Exception as e:
        update_topic_status(state["user_topic"], "failed")
        result = f"❌ Error: {str(e)}"
    
    return {"post_result": result}

def create_instagram_workflow():
    """Create LangGraph workflow for Instagram posting"""
    workflow = StateGraph(InstagramState)
    
    # Add nodes
    workflow.add_node("generate_image", generate_image_url)
    workflow.add_node("generate_caption", generate_caption)
    workflow.add_node("post_instagram", post_to_instagram)
    
    # Define edges
    workflow.set_entry_point("generate_image")
    workflow.add_edge("generate_image", "generate_caption")
    workflow.add_edge("generate_caption", "post_instagram")
    workflow.add_edge("post_instagram", END)
    
    return workflow.compile()

def run_instagram_agent():
    """Run the Instagram posting workflow"""
    app = create_instagram_workflow()
    
    # Initialize state
    initial_state = {
        "image_url": "",
        "image_prompt": "",
        "user_topic": "",
        "caption": "",
        "post_result": ""
    }
    
    # Run workflow
    result = app.invoke(initial_state)
    
    print(f"Topic: {result['user_topic']}")
    print(f"Image URL: {result['image_url']}")
    print(f"Caption: {result['caption']}")
    print(f"Result: {result['post_result']}")
    
    return result

if __name__ == "__main__":
    run_instagram_agent()

#  python insta_agent.py 
