import os
import streamlit as st
from dotenv import load_dotenv

# 1. Initialize environment variables before importing the graph
load_dotenv()

from graph import content_factory_app

# 3. Streamlit Workspace UI Configuration
st.set_page_config(
    page_title="Automated Content Factory",
    page_icon="🏭",
    layout="wide"
)

st.title("🏭 Automated Content Factory")
st.caption("Standalone Multi-Agent Portfolio Engine running via Streamlit & LangGraph")
st.markdown("---")

# Setup layout control parameters via Sidebar
st.sidebar.header("🎯 Engine Control Room")
topic_input = st.sidebar.text_input(
    "Target Topic/Niche:",
    placeholder="e.g., Next.js 15 Server Actions"
)

launch_pipeline = st.sidebar.button("🚀 Run Content Factory", use_container_width=True)

# Graph Invocation & Execution Block
if launch_pipeline:
    if not topic_input:
        st.sidebar.error("Please specify a topic target first!")
    else:
        with st.spinner("🤖 Multi-Agent Graph executing: Hunter searching feeds → Editor building layout → Manager splitting assets..."):
            try:
                # Initialize state schema matching your graph.py definition
                initial_state = {
                    "topic": topic_input,
                    "raw_research": [],
                    "newsletter_draft": "",
                    "social_media_assets": {}
                }
                
                # Execute your existing graph pipeline
                final_output = content_factory_app.invoke(initial_state)
                st.session_state["factory_output"] = final_output
                st.success("🎉 Content bundle compilation successful!")
            except Exception as e:
                st.error(f"Engine Exception Triggered: {str(e)}")

# UI Workspace Rendering (Triggered when data hits Session State)
if "factory_output" in st.session_state:
    out = st.session_state["factory_output"]
    
    col_left, col_right = st.columns([1, 2], gap="large")
    
    with col_left:
        st.subheader("🔗 Verified Sources Pulled")
        for idx, src in enumerate(out.get("raw_research", [])):
            with st.container(border=True):
                st.markdown(f"**{idx + 1}. {src['title']}**")
                st.markdown(f"[Go to Article Link]({src['url']})")
                
    with col_right:
        st.subheader("📦 Final Content Suite")
        
        tab_news, tab_x, tab_li, tab_video = st.tabs([
            "✉️ Newsletter Copy", 
            "🐦 X / Twitter Thread", 
            "💼 LinkedIn Blueprint", 
            "🎬 Short Video Script"
        ])
        
        with tab_news:
            st.markdown(out.get("newsletter_draft", ""))
            
        with tab_x:
            st.markdown(out.get("social_media_assets", {}).get("twitter_thread", ""))
            
        with tab_li:
            st.markdown(out.get("social_media_assets", {}).get("linkedin_post", ""))
            
        with tab_video:
            st.markdown(out.get("social_media_assets", {}).get("video_script", ""))