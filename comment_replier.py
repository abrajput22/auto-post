import requests
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv
import os

load_dotenv()

# Instagram Graph API credentials
PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
IG_USER_ID = os.getenv("IG_USER_ID")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
IG_USERNAME = os.getenv("IG_USERNAME")

def get_post_info(post_id):
    """Get post caption and comments"""
    # Get post caption
    post_url = f"https://graph.facebook.com/v22.0/{post_id}"
    post_params = {
        "fields": "caption",
        "access_token": PAGE_ACCESS_TOKEN
    }
    post_response = requests.get(post_url, params=post_params)
    post_data = post_response.json()
    
    # Get comments and replies
    comments_url = f"https://graph.facebook.com/v22.0/{post_id}/comments"
    comments_params = {
        "fields": "id,text,username,timestamp,replies{id,username}",
        "access_token": PAGE_ACCESS_TOKEN
    }
    comments_response = requests.get(comments_url, params=comments_params)
    comments_data = comments_response.json()
    
    return {
        "caption": post_data.get("caption", ""),
        "comments": comments_data
    }

def generate_reply(comment_text, post_caption):
    """Generate AI reply to comment using post context"""
    llm = ChatOpenAI(
        model="gemini-2.0-flash",
        api_key=GEMINI_API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )
    
    prompt = f"""Generate a friendly reply to this Instagram comment: "{comment_text}"
    
    Post context: "{post_caption}"
    
    Requirements:
    - Use post context to make reply more relevant
    - Keep it under 50 characters
    - Be positive and engaging
    - Add 1 relevant emoji
    - Sound natural and conversational
    
    Examples:
    Post: "Sunset in Santorini" + Comment: "Beautiful!" → Reply: "Thank you! 🌅 Love this place!"
    Post: "Morning coffee" + Comment: "Looks good!" → Reply: "Best way to start! ☕ Try it!"
    
    Generate contextual reply:"""
    
    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content.strip()

def reply_to_comment(comment_id, reply_text):
    """Reply to a specific comment"""
    url = f"https://graph.facebook.com/v22.0/{comment_id}/replies"
    data = {
        "message": reply_text,
        "access_token": PAGE_ACCESS_TOKEN
    }
    
    response = requests.post(url, data=data)
    return response.json()

from db_connection import save_replied_comment as db_save_replied_comment, is_comment_replied

def load_replied_comments():
    """Load list of already replied comment IDs from MongoDB"""
    # This function is now handled by is_comment_replied() for individual checks
    return set()

def save_replied_comment(post_id, comment_id, comment_text="", reply_text="", commenter_username=""):
    """Save replied comment to MongoDB"""
    return db_save_replied_comment(post_id, comment_id, comment_text, reply_text, commenter_username)

def auto_reply_to_post(post_id):
    """Auto-reply to all new comments on a post"""
    print(f"Checking comments for post: {post_id}")
    
    # MongoDB will handle duplicate checking via is_comment_replied()
    replied_comments = set()
    
    # Get post info and comments
    post_info = get_post_info(post_id)
    post_caption = post_info["caption"]
    comments_data = post_info["comments"]
    
    print(f"Post caption: {post_caption[:100]}..." if len(post_caption) > 100 else f"Post caption: {post_caption}")
    
    if "data" not in comments_data:
        print("No comments found or error:", comments_data)
        return
    
    comments = comments_data["data"]
    
    # Filter out already replied comments and our own replies (but keep our comments)
    new_comments = []
    for c in comments:
        # Skip if already replied to this comment (check MongoDB)
        if is_comment_replied(c['id']):
            continue
        
        # Skip if we already replied to this comment (check replies)
        already_replied = False
        if 'replies' in c and 'data' in c['replies']:
            for reply in c['replies']['data']:
                if reply.get('username') == IG_USERNAME:
                    already_replied = True
                    break
        
        if not already_replied:
            new_comments.append(c)
    
    print(f"Found {len(comments)} total comments, {len(new_comments)} new comments")
    
    # Limit to 1 new comment
    limited_comments = new_comments[:1]
    if len(new_comments) > 1:
        print(f"Limiting to 1 comment (skipping {len(new_comments) - 1} comments)")
    
    for comment in limited_comments:
        comment_id = comment["id"]
        comment_text = comment["text"]
        username = comment.get("username", "User")
        
        print(f"\nNew comment by {username}: {comment_text}")
        
        # Generate reply with post context
        reply = generate_reply(comment_text, post_caption)
        print(f"Generated reply: {reply}")
        
        # Post reply
        result = reply_to_comment(comment_id, reply)
        
        if "id" in result:
            print(f"Replied successfully! ID: {result['id']}")
            save_replied_comment(post_id, comment_id, comment_text, reply, username)
        else:
            print(f"Reply failed: {result}")

if __name__ == "__main__":
    # Replace with actual post ID
    post_id = input("Enter Instagram post ID: ")
    auto_reply_to_post(post_id)

    # python comment_replier.py