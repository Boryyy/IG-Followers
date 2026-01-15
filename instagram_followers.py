import json
import requests
from typing import Dict, List, Optional
from datetime import datetime

class InstagramFollowers:
    def __init__(self, config_file: str = "config.json"):
        """
        Initialize Instagram API client with cookies from config file.
        
        Args:
            config_file: Path to JSON config file containing cookies
        """
        self.config_file = config_file
        self.cookies: Dict[str, str] = self._load_cookies()
        self.user_id = self.cookies.get('ds_user_id', '')
        self.session = requests.Session()
        self._setup_session()
    
    def _load_cookies(self) -> Dict[str, str]:
        """Load cookies from config file. Supports both formats:
        - Simple: {"sessionid": "...", "csrftoken": "..."}
        - Full: [{"name": "...", "value": "..."}, ...]
        """
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # If it's a list (old format), convert to dict
            if isinstance(data, list):
                cookie_dict = {}
                for cookie in data:
                    cookie_dict[cookie['name']] = cookie['value']
                return cookie_dict
            
            # If it's already a dict (new format), return as is
            return data
            
        except FileNotFoundError:
            print(f"Error: Config file '{self.config_file}' not found!")
            return {}
        except json.JSONDecodeError:
            print(f"Error: Invalid JSON in config file '{self.config_file}'!")
            return {}
    
    def _setup_session(self):
        """Setup session with cookies and proper headers."""
        cookie_dict = self.cookies
        
        self.session.cookies.update(cookie_dict)
        
        # Set proper headers to avoid useragent mismatch
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': '*/*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'X-Requested-With': 'XMLHttpRequest',
            'X-IG-App-ID': '936619743392459',
            'X-IG-WWW-Claim': '0',
            'X-CSRFToken': cookie_dict.get('csrftoken', ''),
            'Referer': 'https://www.instagram.com/',
            'Origin': 'https://www.instagram.com',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
            'Connection': 'keep-alive',
        })
    
    def get_followers(self, user_id: Optional[str] = None, count: int = 10000, max_id: Optional[str] = None) -> Dict:
        """
        Fetch followers from Instagram API.
        
        Args:
            user_id: Instagram user ID (defaults to user_id from config)
            count: Number of followers to fetch (default: 10000)
            max_id: Pagination cursor for next page
            
        Returns:
            API response as dictionary
        """
        if user_id is None:
            user_id = self.user_id
        url = f"https://www.instagram.com/api/v1/friendships/{user_id}/followers/"
        
        params = {
            'count': count,
            'search_surface': 'follow_list_page'
        }
        
        if max_id:
            params['max_id'] = max_id
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('status') == 'fail':
                print(f"Error: {data.get('message', 'Unknown error')}")
                return data
            
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"Request error: {e}")
            return {'status': 'fail', 'message': str(e)}
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            print(f"Response text: {response.text[:500]}")
            return {'status': 'fail', 'message': 'Invalid JSON response'}
    
    def get_all_followers(self, user_id: Optional[str] = None, max_count: int = 10000) -> List[Dict]:
        """
        Fetch all followers with pagination.
        
        Args:
            user_id: Instagram user ID (defaults to user_id from config)
            max_count: Maximum number of followers to fetch
            
        Returns:
            List of all followers
        """
        if user_id is None:
            user_id = self.user_id
        all_followers = []
        next_max_id = None
        fetched_count = 0
        
        while fetched_count < max_count:
            remaining = max_count - fetched_count
            batch_size = min(100, remaining)  # Instagram typically allows up to 100 per request
            
            response = self.get_followers(user_id, count=batch_size, max_id=next_max_id)
            
            if response.get('status') == 'fail':
                print(f"Failed to fetch followers: {response.get('message')}")
                break
            
            users = response.get('users', [])
            if not users:
                break
            
            all_followers.extend(users)
            fetched_count += len(users)
            
            print(f"Fetched {fetched_count} followers so far...")
            
            # Check for next page
            next_max_id = response.get('next_max_id')
            if not next_max_id:
                break
        
        return all_followers
    
    def get_following(self, user_id: Optional[str] = None, count: int = 10000, max_id: Optional[str] = None) -> Dict:
        """
        Fetch following from Instagram API.
        
        Args:
            user_id: Instagram user ID (defaults to user_id from config)
            count: Number of following to fetch (default: 10000)
            max_id: Pagination cursor for next page
            
        Returns:
            API response as dictionary
        """
        if user_id is None:
            user_id = self.user_id
        url = f"https://www.instagram.com/api/v1/friendships/{user_id}/following/"
        
        params = {
            'count': count
        }
        
        if max_id:
            params['max_id'] = max_id
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('status') == 'fail':
                print(f"Error: {data.get('message', 'Unknown error')}")
                return data
            
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"Request error: {e}")
            return {'status': 'fail', 'message': str(e)}
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            print(f"Response text: {response.text[:500]}")
            return {'status': 'fail', 'message': 'Invalid JSON response'}
    
    def get_all_following(self, user_id: Optional[str] = None, max_count: int = 10000) -> List[Dict]:
        """
        Fetch all following with pagination.
        
        Args:
            user_id: Instagram user ID (defaults to user_id from config)
            max_count: Maximum number of following to fetch
            
        Returns:
            List of all following
        """
        if user_id is None:
            user_id = self.user_id
        all_following = []
        next_max_id = None
        fetched_count = 0
        
        while fetched_count < max_count:
            remaining = max_count - fetched_count
            batch_size = min(100, remaining)  # Instagram typically allows up to 100 per request
            
            response = self.get_following(user_id, count=batch_size, max_id=next_max_id)
            
            if response.get('status') == 'fail':
                print(f"Failed to fetch following: {response.get('message')}")
                break
            
            users = response.get('users', [])
            if not users:
                break
            
            all_following.extend(users)
            fetched_count += len(users)
            
            print(f"Fetched {fetched_count} following so far...")
            
            # Check for next page
            next_max_id = response.get('next_max_id')
            if not next_max_id:
                break
        
        return all_following


def save_usernames_to_txt(users: List[Dict], prefix: str = "followers") -> str:
    """
    Extract usernames from user data and save to a date-stamped txt file.
    
    Args:
        users: List of user dictionaries
        prefix: Prefix for filename (e.g., "followers" or "following")
        
    Returns:
        Path to created txt file
    """
    # Extract usernames
    usernames = []
    for user in users:
        username = user.get('username')
        if username:
            usernames.append(username)
    
    # Create date-stamped filename
    date_str = datetime.now().strftime("%Y-%m-%d")
    txt_filename = f"instagram {prefix} {date_str}.txt"
    
    # Write usernames to txt file (one per line)
    with open(txt_filename, 'w', encoding='utf-8') as f:
        for username in usernames:
            f.write(f"{username}\n")
    
    print(f"\nExtracted {len(usernames)} usernames")
    print(f"Saved to: {txt_filename}")
    
    return txt_filename


def main():
    """Main function to run the script."""
    instagram = InstagramFollowers()
    
    if not instagram.user_id:
        print("Error: 'ds_user_id' not found in config.json!")
        return
    
    print(f"Using user ID: {instagram.user_id}")
    
    # Fetch followers
    print("Fetching followers from Instagram...")
    print("-" * 50)
    followers = instagram.get_all_followers(max_count=10000)
    
    print(f"\nTotal followers fetched: {len(followers)}")
    
    # Save followers to file
    followers_file = "followers.json"
    with open(followers_file, 'w', encoding='utf-8') as f:
        json.dump(followers, f, indent=2, ensure_ascii=False)
    
    print(f"Results saved to {followers_file}")
    
    # Print first few followers as preview
    if followers:
        print("\nFirst 5 followers:")
        for i, follower in enumerate(followers[:5], 1):
            username = follower.get('username', 'N/A')
            full_name = follower.get('full_name', 'N/A')
            print(f"{i}. @{username} - {full_name}")
    
    # Extract followers usernames and save to txt file
    print("\n" + "-" * 50)
    save_usernames_to_txt(followers, prefix="followers")
    
    # Fetch following
    print("\n" + "=" * 50)
    print("Fetching following from Instagram...")
    print("-" * 50)
    following = instagram.get_all_following(max_count=10000)
    
    print(f"\nTotal following fetched: {len(following)}")
    
    # Save following to file
    following_file = "following.json"
    with open(following_file, 'w', encoding='utf-8') as f:
        json.dump(following, f, indent=2, ensure_ascii=False)
    
    print(f"Results saved to {following_file}")
    
    # Print first few following as preview
    if following:
        print("\nFirst 5 following:")
        for i, user in enumerate(following[:5], 1):
            username = user.get('username', 'N/A')
            full_name = user.get('full_name', 'N/A')
            print(f"{i}. @{username} - {full_name}")
    
    # Extract following usernames and save to txt file
    print("\n" + "-" * 50)
    save_usernames_to_txt(following, prefix="following")


if __name__ == "__main__":
    main()
