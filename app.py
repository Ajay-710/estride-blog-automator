import streamlit as st
import requests
import json

# ==========================================
# 🛑 CONFIGURATION (CHANGE THESE)
# ==========================================
APP_PASSWORD = "estride_admin"  # <-- Change this to your secret password!
WEBHOOK_URL = "https://thestrideagency.app.n8n.cloud/webhook/seo-blog-engine" # <-- Put your n8n URL here
# ==========================================

st.set_page_config(page_title="Blog Automation", page_icon="📝")

# --- Initialize Login State ---
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

# ==========================================
# 🔒 LOGIN SCREEN
# ==========================================
if not st.session_state["logged_in"]:
    st.title("🔒 Access Restricted")
    st.write("Please enter the password to access the Blog Automation Engine.")
    
    password_input = st.text_input("Password", type="password")
    
    if st.button("Login"):
        if password_input == APP_PASSWORD:
            st.session_state["logged_in"] = True
            st.rerun()  # Refreshes the page to show the app!
        else:
            st.error("Incorrect password. Please try again.")

# ==========================================
# 🚀 THE MAIN APP (Only shows if logged in)
# ==========================================
else:
    # Optional Logout Button
    col1, col2 = st.columns([0.85, 0.15])
    with col1:
        st.title("Blog Creation Automation")
    with col2:
        if st.button("Logout"):
            st.session_state["logged_in"] = False
            st.rerun()

    # --- STEP 1: IDEATION SCREEN ---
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
                        # Clean up the AI response
                        clean_text = raw_text.strip()
                        if clean_text.startswith("```json"):
                            clean_text = clean_text[7:-3].strip()
                        elif clean_text.startswith("```"):
                            clean_text = clean_text[3:-3].strip()
                            
                        # Parse the JSON
                        topics_list = json.loads(clean_text)
                        
                        # Handle n8n dict wrapping
                        if isinstance(topics_list, dict):
                            if "text" in topics_list:
                                topics_list = json.loads(topics_list["text"])
                            elif "output" in topics_list:
                                topics_list = json.loads(topics_list["output"])
                             
                        st.session_state['topics'] = topics_list
                        st.success("Topics generated!")
                    except Exception as e:
                        st.error("Could not read the AI response as a list.")
                        st.code(raw_text)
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
            with st.spinner("Writing 1,500 words & saving to Google Drive... (~60 seconds)"):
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
