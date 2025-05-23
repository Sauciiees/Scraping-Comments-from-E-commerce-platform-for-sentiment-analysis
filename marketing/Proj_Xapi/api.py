import tweepy
import pandas as pd

# Initialize empty DataFrame at global scope
df = pd.DataFrame()

def get_tweets():
    global df  # This ensures we modify the global df variable
    
    bearer_token = "AAAAAAAAAAAAAAAAAAAAAAVj0QEAAAAA2BYgs%2FIy7PQ21l6Al4XnDsH6ceo%3DdHADQVTQVgArKhBmcsaZkMGKeHfNr048SNNIfulQv4U3v7U5f5"  # Replace with your token
    client = tweepy.Client(bearer_token=bearer_token)
    query = "#แผ่นดินไหว -is:retweet lang:th"

    try:
        tweets = client.search_recent_tweets(
            query=query,
            max_results=10,
            tweet_fields=["created_at", "public_metrics"]
        )
        
        if tweets.data:
            df = pd.DataFrame([{
                "time": tweet.created_at,
                "text": tweet.text,
                "likes": tweet.public_metrics["like_count"],
                "retweets": tweet.public_metrics["retweet_count"]
            } for tweet in tweets.data])
            
            print(f"ดึงข้อมูลสำเร็จ {len(df)} ทวีต:")
            return df  # Return the DataFrame
        else:
            print("ไม่พบทวีตที่ตรงกับเงื่อนไข")
            return pd.DataFrame()  # Return empty DataFrame

    except tweepy.errors.TooManyRequests:
        print("⚠️ ถึงขีดจำกัด Rate Limit! รอ 15 นาที")
        return pd.DataFrame()
    except Exception as e:
        print(f"ข้อผิดพลาด: {e}")
        return pd.DataFrame()

# Call the function and store the result
df = get_tweets()

# Now you can safely print df
print("\nข้อมูลทั้งหมด:")
print(df)
