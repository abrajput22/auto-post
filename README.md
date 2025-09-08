# Instagram Auto Post & Comment Reply

An AI-powered Instagram automation tool that automatically posts content and replies to comments using Gemini 2.0 Flash with LangGraph workflows.

## Features

- 🤖 AI-generated Instagram posts using Gemini 2.0 Flash
- 🖼️ Automatic image generation using Pollinations AI
- 📝 Smart caption generation with hashtags
- 💬 Auto-reply to comments with post context
- 📊 CSV-based topic management
- 🔄 Multiple scheduling options (time-based, file-watcher, manual)
- 🎯 LangGraph workflow orchestration
- 📱 Instagram Graph API integration

## Project Structure

```
auto-post-comment-reply/
├── insta_agent.py         # Main Instagram posting workflow
├── comment_replier.py     # Comment auto-reply functionality
├── auto_scheduler.py      # Time-based auto posting
├── file_watcher.py        # CSV file change monitoring
├── topics.csv            # Topic management
├── replied_comments.txt   # Tracking replied comments
├── requirements.txt       # Dependencies
├── .env.example          # Environment template
└── README.md             # This file
```

## Setup

### Prerequisites

- Python 3.8+
- Facebook Developer Account
- Instagram Business Account
- Gemini API Key
- Instagram Graph API Access

### Installation

1. Clone the repository:
```bash
git clone https://github.com/YOUR_USERNAME/instagram-auto-post-comment-reply.git
cd instagram-auto-post-comment-reply
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:
```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```
PAGE_ACCESS_TOKEN=your_page_access_token_here
IG_USER_ID=your_instagram_user_id_here
GEMINI_API_KEY=your_gemini_api_key_here
IG_USERNAME=your_instagram_username_here
VERIFY_TOKEN=your_webhook_verify_token_here
APP_SECRET=your_facebook_app_secret_here
```

## Usage

### 1. Manual Posting
```bash
python insta_agent.py
```

### 2. Scheduled Posting
```bash
python auto_scheduler.py
```

### 3. File-Watcher Posting
```bash
python file_watcher.py
```
Add new topics to `topics.csv` with status "pending" to trigger auto-posting.

### 4. Comment Auto-Reply
```bash
python comment_replier.py
```
Enter a post ID to auto-reply to new comments on that post.

## Topic Management

Edit `topics.csv` to manage posting topics:
```csv
topic,status
nature photography,pending
modern technology,completed
healthy food,failed
```

- `pending` - Will be posted next
- `completed` - Successfully posted
- `failed` - Failed to post

## Scheduling Options

In `auto_scheduler.py`, uncomment your preferred schedule:
```python
# Every 30 minutes
schedule.every(30).minutes.do(auto_post)

# Every hour
schedule.every().hour.do(auto_post)

# Every day at 10 AM
schedule.every().day.at("10:00").do(auto_post)
```

## How It Works

### Posting Workflow (LangGraph):
1. **Topic Selection**: Gets next pending topic from CSV
2. **Image Generation**: Creates AI image prompt and generates image via Pollinations
3. **Caption Creation**: Generates engaging caption with hashtags
4. **Instagram Posting**: Posts to Instagram via Graph API
5. **Status Update**: Updates topic status in CSV

### Comment Reply Workflow:
1. **Comment Detection**: Monitors specified post for new comments
2. **Context Retrieval**: Gets post caption for context
3. **AI Reply Generation**: Creates contextual reply using Gemini
4. **Comment Reply**: Posts reply via Graph API
5. **Tracking**: Saves replied comment data to MongoDB to prevent duplicates

## Configuration

### AI Settings
- **Image Generation**: Pollinations AI with custom prompts
- **Caption Style**: Viral, engaging, under 150 characters
- **Comment Replies**: Contextual, under 50 characters
- **Model**: Gemini 2.0 Flash for all AI generation

### Posting Limits
- **Auto-scheduler**: Configurable intervals
- **Comment replies**: Limited to 1 per run to avoid spam
- **Image size**: 1080x1080 optimized for Instagram

## API Endpoints

The system uses Instagram Graph API:
- `POST /{ig-user-id}/media` - Create media object
- `POST /{ig-user-id}/media_publish` - Publish media
- `GET /{post-id}/comments` - Get post comments
- `POST /{comment-id}/replies` - Reply to comments

## Required Permissions

- `instagram_basic` - Basic Instagram access
- `instagram_content_publish` - Post content
- `instagram_manage_comments` - Reply to comments
- `pages_show_list` - Access to pages

## Database Setup

### MongoDB Atlas (Recommended)
1. Create free account at [MongoDB Atlas](https://www.mongodb.com/atlas)
2. Create new cluster
3. Create database user
4. Get connection string
5. Add credentials to `.env`

### Test Database Connection
```bash
python db_connection.py
```

## Troubleshooting

- **Posting fails**: Check PAGE_ACCESS_TOKEN and IG_USER_ID
- **Image generation fails**: Verify internet connection for Pollinations API
- **Comment replies fail**: Ensure instagram_manage_comments permission
- **CSV not updating**: Check file permissions and format
- **Gemini errors**: Verify GEMINI_API_KEY is valid
- **Database errors**: Test MongoDB connection with `python db_connection.py`

## File Descriptions

- **`insta_agent.py`**: Core posting logic with LangGraph workflow
- **`comment_replier.py`**: Comment monitoring and auto-reply
- **`auto_scheduler.py`**: Time-based scheduling system
- **`file_watcher.py`**: Monitors CSV changes for auto-posting
- **`topics.csv`**: Topic database with status tracking
- **`db_connection.py`**: MongoDB operations for comment tracking
- **`replied_comments.txt`**: Legacy tracking (now uses MongoDB)

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- 🐛 **Issues**: [GitHub Issues](https://github.com/YOUR_USERNAME/instagram-auto-post-comment-reply/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/YOUR_USERNAME/instagram-auto-post-comment-reply/discussions)

## Acknowledgments

- Facebook Graph API for Instagram integration
- Google Gemini for AI responses
- Pollinations AI for image generation
- LangGraph for workflow orchestration