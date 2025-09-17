import streamlit as st
import requests
import json

st.set_page_config(
    page_title="Tweet Formatter",
    page_icon="🐦",
    layout="centered"
)

st.title("🐦 Tweet Formatter")
st.write("Transform your text into engaging tweets using Gemini AI")

if 'api_key' not in st.session_state:
    st.session_state.api_key = ''

api_key = st.text_input(
    "Gemini API Key", 
    value=st.session_state.api_key,
    type="password",
    placeholder="Enter your Gemini API key..."
)

if api_key:
    st.session_state.api_key = api_key

text_input = st.text_area(
    "Your Text", 
    placeholder="Enter the text you want to format as a tweet...",
    height=100
)

format_type = st.radio(
    "Choose tweet format:",
    ["Simple", "Extended", "Minimal", "Technical"],
    horizontal=True
)

def format_tweet(text, api_key, format_type):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    
    headers = {
        "Content-Type": "application/json"
    }
    
    prompts = {
        "Simple": f"Format this as a clean, professional tweet (max 280 characters). Keep it simple and clear: {text}",
        "Extended": f"Format this as an engaging tweet (max 280 characters). Add relevant hashtags, emojis, and make it catchy: {text}",
        "Minimal": f"Format this as a minimal tweet (max 280 characters). Use only lowercase letters, no emojis, no hashtags, just plain text: {text}",
        "Technical": f"Format this as a technical tweet (max 280 characters). Include relevant keywords, metrics if applicable, and professional tone: {text}"
    }
    
    data = {
        "contents": [{
            "parts": [{
                "text": prompts[format_type]
            }]
        }]
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        
        result = response.json()
        tweet = result['candidates'][0]['content']['parts'][0]['text']
        return tweet.strip()
    
    except requests.exceptions.RequestException as e:
        return f"Error: Failed to connect to Gemini API. {str(e)}"
    except KeyError as e:
        return f"Error: Unexpected response format. {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

if st.button("🚀 Format as Tweet", type="primary"):
    if not api_key:
        st.error("Please enter your Gemini API key")
    elif not text_input:
        st.error("Please enter some text to format")
    else:
        with st.spinner(f"Formatting your {format_type.lower()} tweet..."):
            formatted_tweet = format_tweet(text_input, api_key, format_type)
        
        st.success(f"{format_type} tweet formatted!")
        st.text_area(f"Your {format_type} Tweet:", value=formatted_tweet, height=100, disabled=True)
        
        char_count = len(formatted_tweet)
        if char_count <= 280:
            st.success(f"Character count: {char_count}/280 ✅")
        else:
            st.warning(f"Character count: {char_count}/280 ⚠️ (Too long for Twitter)")

st.markdown("---")
if st.button("🔄 Generate All 4 Formats", type="secondary"):
    if not api_key:
        st.error("Please enter your Gemini API key")
    elif not text_input:
        st.error("Please enter some text to format")
    else:
        st.subheader("All Tweet Formats:")
        
        formats = ["Simple", "Extended", "Minimal", "Technical"]
        cols = st.columns(2)
        
        for i, fmt in enumerate(formats):
            with cols[i % 2]:
                with st.spinner(f"Generating {fmt.lower()}..."):
                    tweet = format_tweet(text_input, api_key, fmt)
                
                st.markdown(f"**{fmt} Format:**")
                st.text_area(f"{fmt}:", value=tweet, height=80, disabled=True, key=f"all_{fmt}")
                
                char_count = len(tweet)
                if char_count <= 280:
                    st.success(f"{char_count}/280 ✅")
                else:
                    st.warning(f"{char_count}/280 ⚠️")
                st.markdown("---")
