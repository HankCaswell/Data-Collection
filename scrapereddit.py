import praw
import markdownify
import os 
import re

# 🔹 Replace these with your Reddit API credentials
CLIENT_ID = "W6Cny8nKqIFq-EmeCoz8eA"
CLIENT_SECRET = "v3VWsRFrK2ZIYwr4fy9EwVCNe6IH_Q"
USER_AGENT = "RedditScraper (by u/your_reddit_username)"

# Initialize Reddit API
reddit = praw.Reddit(
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    user_agent=USER_AGENT
)

# 🔹 Define subreddit and keywords to search
SUBREDDIT_NAME = "FinancialIndependence"
KEYWORDS = ["veteran", "GI Bill", "VR&E", "Grad School", "MBA", "Veteran", "veteran disability", "chapter 35", "VA"]  # Add more keywords here if needed

# Ensure the data directory exists
os.makedirs("data", exist_ok=True)

def fetch_reddit_posts_with_comments(subreddit_name, keyword, limit=50):
    """Fetches posts and their comments from a subreddit containing a specific keyword."""
    subreddit = reddit.subreddit(subreddit_name)
    
    posts = []
    for post in subreddit.search(keyword, limit=limit):
        post_text = f"## {post.title}\n\n{post.selftext}\n\n[🔗 Source]({post.url})\n---"

        # Fetch comments
        post.comments.replace_more(limit=0)
        comments = "\n\n".join(
            [f"**{comment.author}**: {comment.body}" for comment in post.comments[:10]]  # Limit to 10 comments
        )

        full_text = f"{post_text}\n\n### Top Comments:\n\n{comments}\n\n---"
        posts.append(full_text)

    if posts:
        safe_keyword = re.sub(r'[^a-zA-Z0-9]', '_', keyword.lower())
        filename = os.path.join("reddit", f"reddit_{subreddit_name}_{safe_keyword}_comments.md")

        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n\n".join(posts))

        print(f"✅ Saved {len(posts)} posts (with comments) for '{keyword}' to {filename}")
    else:
        print(f"❌ No posts found for '{keyword}'.")

# Loop over keywords and fetch posts with comments
for keyword in KEYWORDS:
    fetch_reddit_posts_with_comments(SUBREDDIT_NAME, keyword)