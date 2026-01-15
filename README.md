# Instagram Followers & Following Script

Fetch Instagram followers and following, then save usernames to text files.

## Setup

```bash
pip install -r requirements.txt
```

Copy `config.example.json` to `config.json` and add your Instagram cookies:
- `sessionid` - Your Instagram session ID
- `csrftoken` - CSRF token
- `ds_user_id` - Your user ID

## Usage

```bash
python instagram_followers.py
```

Outputs:
- `followers.json` - Full follower data
- `following.json` - Full following data
- `instagram followers YYYY-MM-DD.txt` - Followers usernames list
- `instagram following YYYY-MM-DD.txt` - Following usernames list
