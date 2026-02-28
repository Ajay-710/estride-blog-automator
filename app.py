import streamlit as st
import requests
import json
import re

WEBHOOK_URL = "https://thestrideagency.app.n8n.cloud/webhook/seo-blog-engine"

st.set_page_config(page_title="Blog Automation", page_icon="📝")
st.title("Blog Creation Automation")

with st.container():
    st.subheader("Step 1: Ideation")
    keywords = st.text_input("Enter Keywords", placeholder="e.g., Klaviyo flows for Shopify")
    
    if st.button("Generate Topics"):
        if keywords:
            with st.spinner("Brainstorming topics with Claude..."):
                payload = {"action_type": "generate_ideas", "keywords": keywords}
                response = requests.post(WEBHOOK_URL, json=payload)
                
                if response.status_code == 200:
                    raw_text = response.text
                    try:
                        # Clean up the AI response if it accidentally includes markdown
                        clean_text = raw_text.strip()
                        if clean_text.startswith("```json"):
                            clean_text = clean_text[7:-3].strip()
                        elif clean_text.startswith("```"):
                            clean_text = clean_text[3:-3].strip()
                            
                        # Try to parse it into a list
                        topics_list = json.loads(clean_text)
                        
                        # Handle case where n8n wraps it in an object like {"text": "[...]"}
                        if isinstance(topics_list, dict):
                            # The AI node usually outputs to a key named 'text' or 'output'
                            if "text" in topics_list:
                                topics_list = json.loads(topics_list["text"])
                            elif "output" in topics_list:
                                topics_list = json.loads(topics_list["output"])
                             
                        st.session_state['topics'] = topics_list
                        st.success("Topics generated!")
                    except Exception as e:
                        st.error("Could not read the AI response as a list.")
                        st.warning("Here is exactly what n8n sent back (for debugging):")
                        st.code(raw_text) # This will show us the exact error!
                else:
                    st.error(f"Failed to reach n8n. Status Code: {response.status_code}")
        else:
            st.warning("Please enter keywords first.")

# --- STEP 2: SELECTION SCREEN ---
if 'topics' in st.session_state:
    st.divider()
    st.subheader("Step 2: Select a Topic")
    
    selected_topic = st.radio("Choose one to write about:", st.session_state['topics'])
    
    if st.button("Generate Blog Post"):
        with st.spinner("Writing 1,500 words & saving to Google Drive... This takes about 60 seconds..."):
            payload = {"action_type": "write_post", "selected_topic": selected_topic}
            response = requests.post(WEBHOOK_URL, json=payload)
            
            if response.status_code == 200:
                st.success("Blog created successfully!")
                try:
                    doc_url = response.json().get('doc_link', '#')
                    st.markdown(f"### 🎉 [Click here to open your Google Doc]({doc_url})")
                except:
                    st.info("Blog created, but could not parse the link. Check your Google Drive!")
            else:
                st.error("Failed to generate blog. Check n8n logs.")